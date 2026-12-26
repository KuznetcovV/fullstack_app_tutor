from app.core.time import today
from app.schemas.schedule import LessonStatus
import pytest

async def test_schedule_for_one_day_returns_lesson_of_that_weekday(teacher_client, created_solo_student):

    post_response = await teacher_client.post("/lessons/", json={
        "student_id": created_solo_student["id"],
        "day": 0,
        "time_start": "12:00:00",
        "time_end": "13:00:00"
    })
    assert post_response.status_code == 201, post_response.text

    response = await teacher_client.get("/schedule/", params={"date_from": "2026-10-19"})
    assert response.status_code == 200, response.text
    body = response.json()
    assert len(body) == 1, response.text
    first_lesson = body[0]

    assert first_lesson["lesson_date"] == "2026-10-19", response.text
    assert first_lesson["lesson_id"] == post_response.json()["id"], response.text
    assert first_lesson["time_start"] == "12:00:00", response.text
    assert first_lesson["time_end"] == "13:00:00", response.text
    assert first_lesson["status"] == LessonStatus.SCHEDULED


async def test_schedule_for_one_day_returns_empty_list_when_no_lesson_on_that_weekday(teacher_client, created_solo_student):
    
    post_response = await teacher_client.post("/lessons/", json={
        "student_id": created_solo_student["id"],
        "day": 0,
        "time_start": "12:00:00",
        "time_end": "13:00:00"
    })
    assert post_response.status_code == 201, post_response.text
    
    response = await teacher_client.get("/schedule/", params={"date_from": "2026-10-20"})
    assert response.status_code == 200, response.text
    body = response.json()
    assert body == [], response.text


async def test_schedule_for_week_returns_each_lesson_on_its_weekday_date(teacher_client, created_solo_student_and_many_lessons):
    response = await teacher_client.get("/schedule/", params={"date_from": "2026-10-19", "date_to": "2026-10-25"})
    assert response.status_code == 200, response.text
    body = response.json()
    assert len(body) == 3, response.text

    first_lesson = created_solo_student_and_many_lessons[0]
    second_lesson = created_solo_student_and_many_lessons[1]
    third_lesson = created_solo_student_and_many_lessons[2]

    first_lesson_schedule = body[0]
    second_lesson_schedule = body[1]
    third_lesson_schedule = body[2]

    assert first_lesson_schedule["lesson_date"] == "2026-10-20", response.text
    assert first_lesson_schedule["lesson_id"] == first_lesson["id"], response.text
    assert first_lesson_schedule["time_start"] == first_lesson["time_start"], response.text
    assert first_lesson_schedule["time_end"] == first_lesson["time_end"], response.text

    assert second_lesson_schedule["lesson_date"] == "2026-10-22", response.text
    assert second_lesson_schedule["lesson_id"] == second_lesson["id"], response.text
    assert second_lesson_schedule["time_start"] == second_lesson["time_start"], response.text
    assert second_lesson_schedule["time_end"] == second_lesson["time_end"], response.text

    assert third_lesson_schedule["lesson_date"] == "2026-10-24", response.text
    assert third_lesson_schedule["lesson_id"] == third_lesson["id"], response.text
    assert third_lesson_schedule["time_start"] == third_lesson["time_start"], response.text
    assert third_lesson_schedule["time_end"] == third_lesson["time_end"], response.text

async def test_schedule_for_two_weeks_repeats_lesson_every_week(teacher_client, created_solo_student):

    post_response = await teacher_client.post("/lessons/", json={
        "student_id": created_solo_student["id"],
        "day": 0,
        "time_start": "12:00:00",
        "time_end": "13:00:00"
    })
    assert post_response.status_code == 201, post_response.text

    response = await teacher_client.get("/schedule/", params={"date_from": "2026-10-19", "date_to": "2026-11-01"})
    assert response.status_code == 200, response.text
    body = response.json()
    assert len(body) == 2, response.text
    first_lesson = body[0]
    second_lesson = body[1]

    assert first_lesson["lesson_date"] == "2026-10-19", response.text
    assert first_lesson["lesson_id"] == post_response.json()["id"], response.text
    assert first_lesson["time_start"] == "12:00:00", response.text
    assert first_lesson["time_end"] == "13:00:00", response.text

    assert second_lesson["lesson_date"] == "2026-10-26", response.text
    assert second_lesson["lesson_id"] == post_response.json()["id"], response.text
    assert second_lesson["time_start"] == "12:00:00", response.text
    assert second_lesson["time_end"] == "13:00:00", response.text

async def test_schedule_returns_lessons_of_one_day_sorted_by_time(teacher_client, created_solo_student):
    first_post_response = await teacher_client.post("/lessons/", json={
        "student_id": created_solo_student["id"],
        "day": 0,
        "time_start": "15:00:00",
        "time_end": "16:00:00"
    })
    assert first_post_response.status_code == 201, first_post_response.text

    first_lesson_body = first_post_response.json()

    second_post_response = await teacher_client.post("/lessons/", json={
        "student_id": created_solo_student["id"],
        "day": 0,
        "time_start": "12:00:00",
        "time_end": "13:00:00"
    })
    assert second_post_response.status_code == 201, second_post_response.text

    second_lesson_body = second_post_response.json()

    get_response = await teacher_client.get("/schedule/", params={"date_from": "2026-10-19"})
    assert get_response.status_code == 200, get_response.text

    get_body = get_response.json()
    assert len(get_body) == 2

    assert get_body[0]["lesson_id"] == second_lesson_body["id"], get_response.text
    assert get_body[1]["lesson_id"] == first_lesson_body["id"], get_response.text


async def test_schedule_returns_lessons_sorted_by_date_and_time(teacher_client, created_solo_student):
    first_post_response = await teacher_client.post("/lessons/", json={
        "student_id": created_solo_student["id"],
        "day": 1,
        "time_start": "12:00:00",
        "time_end": "13:00:00"
    })
    assert first_post_response.status_code == 201, first_post_response.text

    first_lesson_body = first_post_response.json()

    second_post_response = await teacher_client.post("/lessons/", json={
        "student_id": created_solo_student["id"],
        "day": 0,
        "time_start": "14:00:00",
        "time_end": "15:00:00"
    })
    assert second_post_response.status_code == 201, second_post_response.text

    second_lesson_body = second_post_response.json()

    get_response = await teacher_client.get("/schedule/", params={"date_from": "2026-10-19", "date_to": "2026-10-20"})
    assert get_response.status_code == 200, get_response.text

    get_body = get_response.json()
    assert len(get_body) == 2, get_response.text

    assert get_body[0]["lesson_id"] == second_lesson_body["id"], get_response.text
    assert get_body[1]["lesson_id"] == first_lesson_body["id"], get_response.text

async def test_schedule_includes_lessons_of_all_students(teacher_client, created_many_students_many_lessons):
    students_ids = set(created_many_students_many_lessons.keys())
    count_lessons = sum(len(item) for item in created_many_students_many_lessons.values())
    response = await teacher_client.get("/schedule/", params={"date_from": "2026-10-19", "date_to": "2026-10-25"})
    assert response.status_code == 200, response.text
    body = response.json()

    assert len(body) == count_lessons, response.text
    students_ids_from_response = {item["student_id"] for item in body}

    assert students_ids == students_ids_from_response

async def test_schedule_with_date_from_after_date_to_returns_422(teacher_client):
    response = await teacher_client.get("/schedule/", params={
        "date_from": "2026-10-21", "date_to": "2026-10-19"
    })

    assert response.status_code == 422

async def test_schedule_with_too_long_range_returns_422(teacher_client):
    response = await teacher_client.get("/schedule/", params={
        "date_from": "2026-01-21", "date_to": "2026-10-19"
    })

    assert response.status_code == 422

async def test_schedule_with_max_allowed_range_returns_200(teacher_client):
    response = await teacher_client.get("/schedule/", params={
        "date_from": "2026-10-01", "date_to": "2026-10-31"
    })

    assert response.status_code == 200, response.text

async def test_schedule_with_invalid_date_format_returns_422(teacher_client):
    response = await teacher_client.get("/schedule/", params={
        "date_from": "asd"
    })

    assert response.status_code == 422

async def test_schedule_without_date_from_returns_422(teacher_client):
    response = await teacher_client.get("/schedule/")

    assert response.status_code == 422

async def test_schedule_without_auth_returns_401(client):
    response = await client.get("/schedule/")

    assert response.status_code == 401

async def test_schedule_returns_cancelled_lesson(teacher_client, created_solo_student_and_many_lessons):

    first_lesson_id = created_solo_student_and_many_lessons[0]["id"]
    second_lesson_id = created_solo_student_and_many_lessons[1]["id"]
    third_lesson_id = created_solo_student_and_many_lessons[2]["id"]
    
    first_get_response = await teacher_client.get("/schedule/", params={
        "date_from": "2026-10-19", "date_to": "2026-10-25"
    })

    assert first_get_response.status_code == 200, first_get_response.text
    body = first_get_response.json()
    assert len(body) == 3, first_get_response.text

    assert body[0]["lesson_id"] == first_lesson_id
    assert body[1]["lesson_id"] == second_lesson_id
    assert body[2]["lesson_id"] == third_lesson_id

    post_response = await teacher_client.post("/cancelled-lessons/", json={
        "lesson_id": first_lesson_id,
        "lesson_date": body[0]["lesson_date"]
    })

    assert post_response.status_code == 201, post_response.text

    second_get_response = await teacher_client.get("/schedule/", params={
        "date_from": "2026-10-19", "date_to": "2026-10-25"
    })

    assert second_get_response.status_code == 200, second_get_response.text
    body = second_get_response.json()
    assert len(body) == 3, second_get_response.text
    assert body[0]["lesson_id"] == first_lesson_id
    assert body[1]["lesson_id"] == second_lesson_id
    assert body[2]["lesson_id"] == third_lesson_id

    assert body[0]["status"] == LessonStatus.CANCELLED
    assert body[1]["status"] == LessonStatus.SCHEDULED
    assert body[2]["status"] == LessonStatus.SCHEDULED

async def test_schedule_keeps_cancelled_lesson_on_other_weeks(teacher_client, created_lessons_and_cancelled_lessons):
    cancelled_lessons = created_lessons_and_cancelled_lessons
    first_lesson_id = cancelled_lessons[0]["lesson_id"]
    second_lesson_id = cancelled_lessons[1]["lesson_id"]
    third_lesson_id = cancelled_lessons[2]["lesson_id"]

    response = await teacher_client.get("/schedule/", params={
        "date_from": "2026-10-19", "date_to": "2026-11-01"
    })

    assert response.status_code == 200, response.text
    body = response.json()

    assert len(body) == 6
    assert body[0]["lesson_id"] == first_lesson_id, response.text
    assert body[0]["lesson_date"] == "2026-10-20", response.text
    assert body[0]["status"] == LessonStatus.CANCELLED

    assert body[1]["lesson_id"] == second_lesson_id, response.text
    assert body[1]["lesson_date"] == "2026-10-22", response.text
    assert body[1]["status"] == LessonStatus.CANCELLED

    assert body[2]["lesson_id"] == third_lesson_id, response.text
    assert body[2]["lesson_date"] == "2026-10-24", response.text
    assert body[2]["status"] == LessonStatus.CANCELLED

    assert body[3]["lesson_id"] == first_lesson_id, response.text
    assert body[3]["lesson_date"] == "2026-10-27", response.text
    assert body[3]["status"] == LessonStatus.SCHEDULED

    assert body[4]["lesson_id"] == second_lesson_id, response.text
    assert body[4]["lesson_date"] == "2026-10-29", response.text
    assert body[4]["status"] == LessonStatus.SCHEDULED

    assert body[5]["lesson_id"] == third_lesson_id, response.text
    assert body[5]["lesson_date"] == "2026-10-31", response.text
    assert body[5]["status"] == LessonStatus.SCHEDULED

async def test_schedule_cancelled_lesson_does_not_affect_other_lessons_same_day(teacher_client, created_solo_student_and_lesson):    
    lesson = created_solo_student_and_lesson
    student_id = lesson["student_id"]
    lesson_id = lesson["id"]

    first_post_response = await teacher_client.post("/lessons/", json={
        "student_id": student_id,
        "day": 1,
        "time_start": "13:00:00",
        "time_end": "14:00:00"
    })

    assert first_post_response.status_code == 201, first_post_response.text
    post_body = first_post_response.json()

    first_get_response = await teacher_client.get("/schedule/", params={
            "date_from": "2026-10-19", "date_to": "2026-10-21"
        })

    assert first_get_response.status_code == 200, first_get_response.text
    assert len(first_get_response.json()) == 2

    second_post_response = await teacher_client.post("/cancelled-lessons/", json={
        "lesson_id": post_body["id"],
        "lesson_date": "2026-10-20"
    })

    assert second_post_response.status_code == 201, second_post_response.text

    second_get_response = await teacher_client.get("/schedule/", params={
            "date_from": "2026-10-19", "date_to": "2026-10-21"
        })

    assert second_get_response.status_code == 200, second_get_response.text
    assert len(second_get_response.json()) == 2

    get_body = second_get_response.json()
    assert get_body[0]["lesson_id"] == lesson_id
    assert get_body[0]["time_start"] == lesson["time_start"]
    assert get_body[0]["time_end"] == lesson["time_end"]
    assert get_body[0]["status"] == LessonStatus.SCHEDULED

    assert get_body[1]["status"] == LessonStatus.CANCELLED

async def test_schedule_cancelled_lesson_outside_range_is_ignored(teacher_client, created_solo_student_and_many_lessons):
    lessons = created_solo_student_and_many_lessons
    first_lesson = lessons[0]
    second_lesson = lessons[1]
    third_lesson = lessons[2]

    post_response = await teacher_client.post("/cancelled-lessons/", json={
        "lesson_id": first_lesson["id"],
        "lesson_date": "2026-10-27"
    })

    assert post_response.status_code == 201, post_response.text

    get_response = await teacher_client.get("/schedule/", params={
            "date_from": "2026-10-19", "date_to": "2026-10-25"
        })

    assert get_response.status_code == 200, get_response.text
    body = get_response.json()
    assert len(body) == 3, get_response.text
    assert body[0]["lesson_id"] == first_lesson["id"]
    assert body[0]["status"] == LessonStatus.SCHEDULED
    assert body[1]["lesson_id"] == second_lesson["id"]
    assert body[1]["status"] == LessonStatus.SCHEDULED
    assert body[2]["lesson_id"] == third_lesson["id"]
    assert body[2]["status"] == LessonStatus.SCHEDULED

async def test_schedule_returns_transferred_from_lesson(created_solo_student_and_lesson, teacher_client):
    lesson_id = created_solo_student_and_lesson["id"]
    transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-24",
        "new_time_start": "13:00:00",
        "new_time_end": "14:00:00"
    })

    assert transfer_response.status_code == 201, transfer_response.text
    

    schedule_response = await teacher_client.get("/schedule/", params={"date_from": "2026-12-22", "date_to": "2026-12-23"})
    assert schedule_response.status_code == 200, schedule_response.text

    schedule_body = schedule_response.json()
    assert len(schedule_body) == 1

    lesson = schedule_body[0]
    
    assert lesson["status"] == LessonStatus.TRANSFERRED_FROM
    assert lesson["lesson_id"] == lesson_id
    assert lesson["lesson_date"] == "2026-12-22"
    assert lesson["old_date"] == "2026-12-22"
    assert lesson["time_start"] == "12:00:00"
    assert lesson["time_end"] == "13:00:00"

async def test_schedule_returns_transferred_to_lesson(created_solo_student_and_lesson, teacher_client):
    lesson_id = created_solo_student_and_lesson["id"]
    transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-24",
        "new_time_start": "13:00:00",
        "new_time_end": "14:00:00"
    })

    assert transfer_response.status_code == 201, transfer_response.text
    schedule_response = await teacher_client.get("/schedule/", params={"date_from": "2026-12-23", "date_to": "2026-12-24"})
    assert schedule_response.status_code == 200, schedule_response.text

    schedule_body = schedule_response.json()
    assert len(schedule_body) == 1

    lesson = schedule_body[0]

    assert transfer_response.json()["id"] == lesson["transfer_id"]

    assert lesson["status"] == LessonStatus.TRANSFERRED_TO
    assert lesson["lesson_id"] == lesson_id
    assert lesson["lesson_date"] == "2026-12-24"
    assert lesson["old_date"] == "2026-12-22"
    assert lesson["new_date"] == "2026-12-24"
    assert lesson["time_start"] == "13:00:00"
    assert lesson["time_end"] == "14:00:00"

async def test_schedule_returns_both_transfer_entries_on_same_date(created_solo_student_and_lesson, teacher_client):
    lesson_id = created_solo_student_and_lesson["id"]
    transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-22",
        "new_time_start": "13:00:00",
        "new_time_end": "14:00:00"
    })

    assert transfer_response.status_code == 201, transfer_response.text
    schedule_response = await teacher_client.get("/schedule/", params={"date_from": "2026-12-22", "date_to": "2026-12-22"})
    assert schedule_response.status_code == 200, schedule_response.text

    schedule_body = schedule_response.json()
    assert len(schedule_body) == 2, schedule_response.text

    first_lesson, second_lesson = schedule_body[0], schedule_body[1]

    assert transfer_response.json()["id"] == first_lesson["transfer_id"]
    assert transfer_response.json()["id"] == second_lesson["transfer_id"]

    assert first_lesson["status"] == LessonStatus.TRANSFERRED_FROM, schedule_response.text
    assert first_lesson["lesson_id"] == lesson_id, schedule_response.text
    assert first_lesson["lesson_date"] == "2026-12-22", schedule_response.text
    assert first_lesson["old_date"] == "2026-12-22", schedule_response.text
    assert first_lesson["new_date"] == "2026-12-22", schedule_response.text
    assert first_lesson["time_start"] == "12:00:00", schedule_response.text
    assert first_lesson["time_end"] == "13:00:00", schedule_response.text

    assert second_lesson["status"] == LessonStatus.TRANSFERRED_TO, schedule_response.text
    assert second_lesson["lesson_id"] == lesson_id, schedule_response.text
    assert second_lesson["lesson_date"] == "2026-12-22", schedule_response.text
    assert second_lesson["old_date"] == "2026-12-22", schedule_response.text
    assert second_lesson["new_date"] == "2026-12-22", schedule_response.text
    assert second_lesson["time_start"] == "13:00:00", schedule_response.text
    assert second_lesson["time_end"] == "14:00:00", schedule_response.text

async def test_schedule_returns_both_transfer_entries_in_date_range(created_solo_student_and_lesson, teacher_client):
    lesson_id = created_solo_student_and_lesson["id"]
    transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-24",
        "new_time_start": "13:00:00",
        "new_time_end": "14:00:00"
    })

    assert transfer_response.status_code == 201, transfer_response.text
    schedule_response = await teacher_client.get("/schedule/", params={"date_from": "2026-12-22", "date_to": "2026-12-24"})
    assert schedule_response.status_code == 200, schedule_response.text

    schedule_body = schedule_response.json()
    assert len(schedule_body) == 2, schedule_response.text

    first_lesson, second_lesson = schedule_body[0], schedule_body[1]

    assert transfer_response.json()["id"] == second_lesson["transfer_id"]

    assert first_lesson["status"] == LessonStatus.TRANSFERRED_FROM, schedule_response.text
    assert first_lesson["lesson_id"] == lesson_id, schedule_response.text
    assert first_lesson["lesson_date"] == "2026-12-22", schedule_response.text
    assert first_lesson["old_date"] == "2026-12-22", schedule_response.text
    assert first_lesson["new_date"] == "2026-12-24", schedule_response.text
    assert first_lesson["time_start"] == "12:00:00", schedule_response.text
    assert first_lesson["time_end"] == "13:00:00", schedule_response.text

    assert second_lesson["status"] == LessonStatus.TRANSFERRED_TO, schedule_response.text
    assert second_lesson["lesson_id"] == lesson_id, schedule_response.text
    assert second_lesson["lesson_date"] == "2026-12-24", schedule_response.text
    assert second_lesson["old_date"] == "2026-12-22", schedule_response.text
    assert second_lesson["new_date"] == "2026-12-24", schedule_response.text
    assert second_lesson["time_start"] == "13:00:00", schedule_response.text
    assert second_lesson["time_end"] == "14:00:00", schedule_response.text

async def test_schedule_returns_lessons_with_different_statuses(created_solo_student_and_lesson, teacher_client):
    lesson_id = created_solo_student_and_lesson["id"]
    transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-24",
        "new_time_start": "13:00:00",
        "new_time_end": "14:00:00"
    })

    assert transfer_response.status_code == 201, transfer_response.text

    cancel_response = await teacher_client.post("/cancelled-lessons/", json={
        "lesson_id": lesson_id,
        "lesson_date": "2026-12-29"
    })

    assert cancel_response.status_code == 201, cancel_response.text

    schedule_response = await teacher_client.get("/schedule/", params={"date_from": "2026-12-14", "date_to": "2026-12-30"})
    assert schedule_response.status_code == 200, schedule_response.text

    schedule_body = schedule_response.json()
    assert len(schedule_body) == 4, schedule_response.text

    first_lesson, second_lesson = schedule_body[0], schedule_body[1]
    third_lesson, fourth_lesson = schedule_body[2], schedule_body[3]

    assert first_lesson["status"] == LessonStatus.SCHEDULED, schedule_response.text
    assert second_lesson["status"] == LessonStatus.TRANSFERRED_FROM, schedule_response.text
    assert third_lesson["status"] == LessonStatus.TRANSFERRED_TO, schedule_response.text
    assert fourth_lesson["status"] == LessonStatus.CANCELLED, schedule_response.text

async def test_schedule_sorts_transferred_and_scheduled_lessons(created_solo_student_and_many_lessons, teacher_client):
    lesson_for_transfer_id = created_solo_student_and_many_lessons[0]["id"]
    transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_for_transfer_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-24",
        "new_time_start": "11:00:00",
        "new_time_end": "12:00:00"
    })

    assert transfer_response.status_code == 201, transfer_response.text

    schedule_response = await teacher_client.get("/schedule/", params={"date_from": "2026-12-24", "date_to": "2026-12-24"})
    assert schedule_response.status_code == 200, schedule_response.text

    schedule_body = schedule_response.json()
    assert len(schedule_body) == 2, schedule_response.text

    first_lesson, second_lesson = schedule_body[0], schedule_body[1]

    assert first_lesson["status"] == LessonStatus.TRANSFERRED_TO, schedule_response.text
    assert second_lesson["status"] == LessonStatus.SCHEDULED, schedule_response.text

async def test_free_slots_returns_full_workday_when_no_lessons(teacher_client):
    response = await teacher_client.get("/schedule/free-slots", params={
        "date_from": "2026-12-26"
    })

    assert response.status_code == 200, response.text

    body = response.json()

    assert len(body) == 1
    assert body[0]["actual_date"] == "2026-12-26", response.text
    assert body[0]["time_start"] == "09:00:00", response.text
    assert body[0]["time_end"] == "22:00:00", response.text

async def test_free_slots_returns_gaps_between_lessons(created_solo_student, teacher_client):
    student_id = created_solo_student["id"]
    today_const = today()
    today_weekday = today_const.weekday()

    first_post_response = await teacher_client.post("/lessons/", json={
        "student_id": student_id,
        "day": today_weekday,
        "time_start": "12:00:00",
        "time_end": "13:00:00"
    })

    assert first_post_response.status_code == 201, first_post_response.text

    second_post_response = await teacher_client.post("/lessons/", json={
        "student_id": student_id,
        "day": today_weekday,
        "time_start": "14:00:00",
        "time_end": "15:00:00"
    })

    assert second_post_response.status_code == 201, second_post_response.text

    get_response = await teacher_client.get("/schedule/free-slots", params={
        "date_from": today_const.isoformat()
    })

    assert get_response.status_code == 200, get_response.text

    body = get_response.json()

    assert len(body) == 3, get_response.text
    assert body[0]["time_start"] == "09:00:00", get_response.text
    assert body[0]["time_end"] == "12:00:00", get_response.text

    assert body[1]["time_start"] == "13:00:00", get_response.text
    assert body[1]["time_end"] == "14:00:00", get_response.text

    assert body[2]["time_start"] == "15:00:00", get_response.text
    assert body[2]["time_end"] == "22:00:00", get_response.text

async def test_free_slots_returns_empty_list_when_day_is_fully_booked(created_solo_student, teacher_client):
    student_id = created_solo_student["id"]
    today_const = today()
    today_weekday = today_const.weekday()

    post_response = await teacher_client.post("/lessons/", json={
        "student_id": student_id,
        "day": today_weekday,
        "time_start": "09:00:00",
        "time_end": "22:00:00"
    })

    assert post_response.status_code == 201, post_response.text

    get_response = await teacher_client.get("/schedule/free-slots", params={
        "date_from": today_const.isoformat()
    })

    assert get_response.status_code == 200, get_response.text

    body = get_response.json()
    assert body == []

async def test_free_slots_does_not_return_zero_length_intervals(created_solo_student, teacher_client):
    student_id = created_solo_student["id"]
    today_const = today()
    today_weekday = today_const.weekday()

    first_post_response = await teacher_client.post("/lessons/", json={
        "student_id": student_id,
        "day": today_weekday,
        "time_start": "12:00:00",
        "time_end": "13:00:00"
    })

    assert first_post_response.status_code == 201, first_post_response.text

    second_post_response = await teacher_client.post("/lessons/", json={
        "student_id": student_id,
        "day": today_weekday,
        "time_start": "13:00:00",
        "time_end": "14:00:00"
    })

    assert second_post_response.status_code == 201, second_post_response.text

    get_response = await teacher_client.get("/schedule/free-slots", params={
        "date_from": today_const.isoformat()
    })

    assert get_response.status_code == 200, get_response.text

    body = get_response.json()

    assert len(body) == 2, get_response.text

    assert body[0]["time_start"] == "09:00:00", get_response.text
    assert body[0]["time_end"] == "12:00:00", get_response.text

    assert body[1]["time_start"] == "14:00:00", get_response.text
    assert body[1]["time_end"] == "22:00:00", get_response.text


async def test_free_slots_returns_intervals_for_multiple_dates(created_solo_student_and_many_lessons, teacher_client):
    response = await teacher_client.get("/schedule/free-slots", params={
        "date_from": "2026-12-21",
        "date_to": "2026-12-24"
    })

    assert response.status_code == 200, response.text

    body = response.json()
    assert len(body) == 6

    assert body[0]["actual_date"] == "2026-12-21"
    assert body[0]["time_start"] == "09:00:00"
    assert body[0]["time_end"] == "22:00:00"

    assert body[1]["actual_date"] == "2026-12-22"
    assert body[1]["time_start"] == "09:00:00"
    assert body[1]["time_end"] == "12:00:00"
    assert body[2]["actual_date"] == "2026-12-22"
    assert body[2]["time_start"] == "13:00:00"
    assert body[2]["time_end"] == "22:00:00"

    assert body[3]["actual_date"] == "2026-12-23"
    assert body[3]["time_start"] == "09:00:00"
    assert body[3]["time_end"] == "22:00:00"

    assert body[4]["actual_date"] == "2026-12-24"
    assert body[4]["time_start"] == "09:00:00"
    assert body[4]["time_end"] == "12:00:00"
    assert body[5]["actual_date"] == "2026-12-24"
    assert body[5]["time_start"] == "13:00:00"
    assert body[5]["time_end"] == "22:00:00"

async def test_free_slots_ignores_cancelled_lesson(created_solo_student_and_lesson, teacher_client):
    lesson_id = created_solo_student_and_lesson["id"]

    cancel_response = await teacher_client.post("/cancelled-lessons/", json={
        "lesson_id": lesson_id,
        "lesson_date": "2026-12-22"
    })

    assert cancel_response.status_code == 201, cancel_response.text

    get_response = await teacher_client.get("/schedule/free-slots", params={
        "date_from": "2026-12-22"
    })

    assert get_response.status_code == 200, get_response.text

    body = get_response.json()

    assert len(body) == 1

    assert body[0]["actual_date"] == "2026-12-22"
    assert body[0]["time_start"] == "09:00:00"
    assert body[0]["time_end"] == "22:00:00"

async def test_free_slots_ignores_transferred_from_lesson(created_solo_student_and_lesson, teacher_client):
    lesson_id = created_solo_student_and_lesson["id"]

    transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-23",
        "new_time_start": "12:00:00",
        "new_time_end": "13:00:00"
    })

    assert transfer_response.status_code == 201, transfer_response.text

    get_response = await teacher_client.get("/schedule/free-slots", params={
        "date_from": "2026-12-22"
    })

    assert get_response.status_code == 200, get_response.text

    body = get_response.json()

    assert len(body) == 1

    assert body[0]["actual_date"] == "2026-12-22"
    assert body[0]["time_start"] == "09:00:00"
    assert body[0]["time_end"] == "22:00:00"

async def test_free_slots_accounts_for_transferred_to_lesson(created_solo_student_and_lesson, teacher_client):
    lesson_id = created_solo_student_and_lesson["id"]

    transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-23",
        "new_time_start": "12:00:00",
        "new_time_end": "13:00:00"
    })

    assert transfer_response.status_code == 201, transfer_response.text

    get_response = await teacher_client.get("/schedule/free-slots", params={
        "date_from": "2026-12-23"
    })

    assert get_response.status_code == 200, get_response.text

    body = get_response.json()

    assert len(body) == 2

    assert body[0]["actual_date"] == "2026-12-23"
    assert body[0]["time_start"] == "09:00:00"
    assert body[0]["time_end"] == "12:00:00"

    assert body[1]["time_start"] == "13:00:00"
    assert body[1]["time_end"] == "22:00:00"

@pytest.mark.parametrize("time_start, time_end", [("23:00:00", "23:30:00"), ("07:00:00", "08:00:00")])
async def test_free_slots_ignores_lessons_outside_workday(time_start, time_end, created_solo_student, teacher_client):
    post_response = await teacher_client.post("/lessons/", json={
        "student_id": created_solo_student["id"],
        "day": 1,
        "time_start": time_start,
        "time_end": time_end
    })

    assert post_response.status_code == 201, post_response.text

    get_response = await teacher_client.get("/schedule/free-slots", params={
        "date_from": "2026-12-22"
    })

    assert get_response.status_code == 200, get_response.text

    body = get_response.json()

    assert len(body) == 1
    assert body[0]["time_start"] == "09:00:00"
    assert body[0]["time_end"] == "22:00:00"

@pytest.mark.parametrize("lesson_time_start, lesson_time_end, interval_time_start, interval_time_end", 
                         [
                            ("21:00:00", "23:00:00", "09:00:00", "21:00:00"),
                            ("08:30:00", "09:30:00", "09:30:00", "22:00:00")
                         ]
                        )
async def test_free_slots_handles_lessons_crossing_workday_boundaries(lesson_time_start, 
                                                                      lesson_time_end, 
                                                                      interval_time_start, 
                                                                      interval_time_end, 
                                                                      created_solo_student, 
                                                                      teacher_client):
    post_response = await teacher_client.post("/lessons/", json={
        "student_id": created_solo_student["id"],
        "day": 1,
        "time_start": lesson_time_start,
        "time_end": lesson_time_end
    })

    assert post_response.status_code == 201, post_response.text

    get_response = await teacher_client.get("/schedule/free-slots", params={
        "date_from": "2026-12-22"
    })

    assert get_response.status_code == 200, get_response.text

    body = get_response.json()

    assert len(body) == 1
    assert body[0]["time_start"] == interval_time_start
    assert body[0]["time_end"] == interval_time_end

async def test_free_slots_rejects_invalid_date_range(teacher_client):
    response = await teacher_client.get("/schedule/free-slots", params={
        "date_from": "2026-12-23",
        "date_to": "2026-12-21"
    })

    assert response.status_code == 422, response.text

async def test_free_slots_rejects_too_long_date_range(teacher_client):
    response = await teacher_client.get("/schedule/free-slots", params={
        "date_from": "2026-11-23",
        "date_to": "2026-12-31"
    })

    assert response.status_code == 422, response.text