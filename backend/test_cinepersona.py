"""
CinePersona end-to-end test suite.
Tests the FastAPI app directly via ASGI transport (no separate server needed).
"""
import asyncio
import json
import sys
import os

import httpx

# Use ASGI transport to test the app directly
from app.main import app

passed = 0
failed = 0


def log(result: bool, test: str, detail: str = ""):
    global passed, failed
    if result:
        passed += 1
        print(f"  PASS  {test}")
    else:
        failed += 1
        print(f"  FAIL  {test}")
        if detail:
            print(f"        {detail}")


async def test_health(client: httpx.AsyncClient):
    r = await client.get("/api/health")
    log(r.status_code == 200, "GET /api/health")
    log(r.json().get("status") == "ok", "health status == ok")


async def test_v1_health(client: httpx.AsyncClient):
    r = await client.get("/api/v1/health")
    log(r.status_code == 200, "GET /api/v1/health")
    log(r.json().get("service") == "CinePersona", "v1 health service == CinePersona")


async def test_root(client: httpx.AsyncClient):
    r = await client.get("/")
    log(r.status_code == 200, "GET / root 200")
    log(r.json().get("name") == "CinePersona", "root name == CinePersona")


async def test_recommend_validation(client: httpx.AsyncClient):
    """Edge case: query too short"""
    r = await client.post("/api/v1/agent/recommend", json={
        "user_id": "tester", "query": "hi", "limit": 3
    })
    log(r.status_code == 422, "short query returns 422")


async def test_recommend_long_query(client: httpx.AsyncClient):
    """Edge case: query too long"""
    r = await client.post("/api/v1/agent/recommend", json={
        "user_id": "tester", "query": "x" * 600, "limit": 3
    })
    log(r.status_code == 422, "long query returns 422")


async def test_recommend_special_chars(client: httpx.AsyncClient):
    """Edge case: special characters"""
    r = await client.post("/api/v1/agent/recommend", json={
        "user_id": "tester",
        "query": "I want a movie with @#$%^&* special effects!",
        "limit": 3
    })
    code = r.status_code
    log(code == 200 or code == 500, f"special chars returns 200 or 500 (got {code})")
    if code == 200:
        d = r.json()
        log("recommendations" in d, "has recommendations")
        log("session_id" in d, "has session_id")
        log("confidence" in d, "has confidence")


async def test_recommend_happy_path(client: httpx.AsyncClient):
    """Happy path"""
    r = await client.post("/api/v1/agent/recommend", json={
        "user_id": "tester",
        "query": "I feel lonely and want emotional sci-fi but not depressing",
        "limit": 3
    })
    code = r.status_code
    log(code == 200, f"recommend happy path 200 (got {code})")
    if code != 200:
        print(f"        Body: {r.text[:300]}")
        return None
    d = r.json()
    log("session_id" in d, "session_id present")
    log("understanding" in d, "understanding present")
    log("confidence" in d, "confidence present")
    log("recommendations" in d, "recommendations present")
    recs = d.get("recommendations", [])
    log(len(recs) > 0, f"at least 1 recommendation (got {len(recs)})")
    for i, rec in enumerate(recs):
        log("movie_id" in rec, f"rec[{i}] has movie_id")
        log("title" in rec, f"rec[{i}] has title")
        log("match_score" in rec, f"rec[{i}] has match_score")
        log("reason" in rec, f"rec[{i}] has reason")
        log(rec.get("match_score", 0) > 0, f"rec[{i}] match_score > 0 (got {rec.get('match_score')})")
    u = d["understanding"]
    log("mood" in u, "understanding has mood")
    log("energy" in u, "understanding has energy")
    log("intent" in u, "understanding has intent")
    return d["session_id"]


async def test_recommend_niche(client: httpx.AsyncClient):
    """Edge case: niche query that may not match well"""
    r = await client.post("/api/v1/agent/recommend", json={
        "user_id": "tester",
        "query": "A very obscure Mongolian historical epic with magical realism",
        "limit": 3
    })
    log(r.status_code == 200, f"niche query 200 (got {r.status_code})")
    if r.status_code == 200:
        d = r.json()
        log(isinstance(d.get("recommendations"), list), "recommendations is list")
        log(d.get("confidence", 0) >= 0, f"confidence >= 0 ({d.get('confidence')})")


async def test_concurrent(client: httpx.AsyncClient):
    """Edge case: concurrent requests"""
    async def req(q):
        return await client.post("/api/v1/agent/recommend", json={
            "user_id": "tester_conc", "query": q, "limit": 3
        })
    r1, r2 = await asyncio.gather(
        req("I want a funny comedy"),
        req("A thrilling action movie"),
    )
    log(r1.status_code == 200, f"concurrent req1 200 (got {r1.status_code})")
    log(r2.status_code == 200, f"concurrent req2 200 (got {r2.status_code})")


async def test_chat_invalid_session(client: httpx.AsyncClient):
    """Edge case: chat with invalid session"""
    r = await client.post("/api/v1/agent/chat", json={
        "user_id": "tester",
        "session_id": "nonexistent_session",
        "message": "Something faster",
    })
    log(r.status_code == 200, f"chat invalid session 200 (got {r.status_code})")
    if r.status_code == 200:
        d = r.json()
        log("message" in d, "chat has message")
        log("session_id" in d, "chat has session_id")


async def test_feedback_all_actions(client: httpx.AsyncClient):
    actions = ["like", "dislike", "watched", "reject", "save"]
    for action in actions:
        r = await client.post("/api/v1/feedback", json={
            "user_id": "tester", "movie_id": 329865, "action": action,
        })
        ok = r.status_code == 200 and r.json().get("success") is True
        log(ok, f"POST /feedback {action}")


async def test_feedback_invalid_action(client: httpx.AsyncClient):
    r = await client.post("/api/v1/feedback", json={
        "user_id": "tester", "movie_id": 329865, "action": "invalid"
    })
    log(r.status_code == 422, "invalid feedback action 422")


async def test_feedback_missing_fields(client: httpx.AsyncClient):
    r = await client.post("/api/v1/feedback", json={"movie_id": 1, "action": "like"})
    log(r.status_code == 422, "feedback missing user_id 422")


async def test_get_persona(client: httpx.AsyncClient):
    r = await client.get("/api/v1/users/tester/persona")
    log(r.status_code == 200, "GET persona 200")
    if r.status_code == 200:
        d = r.json()
        log("user_id" in d, "persona has user_id")
        log("persona" in d, "persona has persona key")


async def test_get_persona_nonexistent(client: httpx.AsyncClient):
    r = await client.get("/api/v1/users/nonexistent_user/persona")
    log(r.status_code == 200, "nonexistent user persona 200 (auto-creates)")


async def test_get_history(client: httpx.AsyncClient):
    r = await client.get("/api/v1/users/tester/history")
    log(r.status_code == 200, "GET history 200")
    if r.status_code == 200:
        d = r.json()
        log("history" in d, "history has history key")
        log(isinstance(d.get("history"), list), "history is list")


async def test_get_history_fresh(client: httpx.AsyncClient):
    r = await client.get("/api/v1/users/fresh_user_xyz/history")
    log(r.status_code == 200, "fresh user history 200")
    log(len(r.json().get("history", [])) == 0, "fresh history is empty")


async def test_movies_search(client: httpx.AsyncClient):
    r = await client.get("/api/v1/movies/search?q=arrival&limit=10")
    log(r.status_code == 200, f"search 200 (got {r.status_code})")
    if r.status_code == 200:
        log(isinstance(r.json(), list), "search result is list")


async def test_movies_search_no_results(client: httpx.AsyncClient):
    r = await client.get("/api/v1/movies/search?q=zzzzznotamoviezzzz")
    log(r.status_code == 200, "search no results 200")
    log(len(r.json()) == 0, "no results is empty list")


async def test_movies_search_missing_q(client: httpx.AsyncClient):
    r = await client.get("/api/v1/movies/search")
    log(r.status_code == 422, "search missing q 422")


async def test_movie_detail_nonexistent(client: httpx.AsyncClient):
    r = await client.get("/api/v1/movies/999999999")
    log(r.status_code == 200, "nonexistent movie detail 200")


async def test_movie_detail_valid(client: httpx.AsyncClient):
    r = await client.get("/api/v1/movies/550")
    log(r.status_code == 200, f"valid movie detail 200 (got {r.status_code})")
    if r.status_code == 200:
        d = r.json()
        log(d is not None, "returns data")
        if d:
            log("title" in d, "has title")


async def test_similar_no_corpus(client: httpx.AsyncClient):
    r = await client.get("/api/v1/movies/999999999/similar")
    log(r.status_code == 200, f"similar nonexistent 200 (got {r.status_code})")
    if r.status_code == 200:
        log(r.json() == [], "similar nonexistent returns []")


async def test_clear_memory(client: httpx.AsyncClient):
    r = await client.delete("/api/v1/users/tester/memory")
    log(r.status_code == 200, "clear memory 200")
    log(r.json().get("success") is True, "memory clear success true")


async def main():
    from app.db.database import engine
    from app.db.models import Base
    from app.rag.retriever import ensure_collection

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    ensure_collection()

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test", timeout=httpx.Timeout(120.0)) as client:
        print("=" * 60)
        print("CinePersona E2E Test Suite (ASGI direct)")
        print("=" * 60)

        sections = [
            ("Health", [
                test_health, test_v1_health, test_root,
            ]),
            ("Agent / Recommend — Validation", [
                test_recommend_validation, test_recommend_long_query,
            ]),
            ("Agent / Recommend — Functional", [
                test_recommend_special_chars, test_recommend_happy_path,
                test_recommend_niche, test_concurrent,
            ]),
            ("Agent / Chat", [
                test_chat_invalid_session,
            ]),
            ("Feedback", [
                test_feedback_all_actions, test_feedback_invalid_action,
                test_feedback_missing_fields,
            ]),
            ("Users / Persona", [
                test_get_persona, test_get_persona_nonexistent,
                test_get_history, test_get_history_fresh,
            ]),
            ("Movies", [
                test_movies_search, test_movies_search_no_results,
                test_movies_search_missing_q, test_movie_detail_nonexistent,
                test_movie_detail_valid, test_similar_no_corpus,
            ]),
            ("Memory", [
                test_clear_memory,
            ]),
        ]

        for name, tests in sections:
            print(f"\n--- {name} ---")
            for t in tests:
                await t(client)

        print("\n" + "=" * 60)
        total = passed + failed
        print(f"Results: {passed}/{total} passed, {failed}/{total} failed")
        print("=" * 60)
        return failed == 0


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
