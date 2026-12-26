

async def test_create_transferred_lesson_success(teacher_client, created_solo_student_and_lesson):
    lesson_id = created_solo_student_and_lesson["id"]
    post_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-23",
        "new_time_start": "12:00:00",
        "new_time_end": "13:00:00"
    })

    assert post_response.status_code == 201, post_response.text
    
    body = post_response.json()
    assert body["lesson_id"] == lesson_id
    assert body["old_date"] == "2026-12-22"
    assert body["new_date"] == "2026-12-23"
    assert body["new_time_start"] == "12:00:00"
    assert body["new_time_end"] == "13:00:00"

async def test_create_transferred_lesson_same_date(teacher_client, created_solo_student_and_lesson):
    lesson_id = created_solo_student_and_lesson["id"]
    post_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-22",
        "new_time_start": "12:30:00",
        "new_time_end": "13:30:00"
    })

    assert post_response.status_code == 201, post_response.text
    
    body = post_response.json()
    assert body["new_date"] == "2026-12-22"
    assert body["new_time_start"] == "12:30:00"
    assert body["new_time_end"] == "13:30:00"

async def test_create_transfer_rejects_nonexistent_lesson(teacher_client):
    post_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": -1,
        "old_date": "2026-12-22",
        "new_date": "2026-12-22",
        "new_time_start": "13:00:00",
        "new_time_end": "14:00:00"
    })

    assert post_response.status_code == 404, post_response.text

async def test_create_transfer_rejects_weekday_mismatch(teacher_client, created_solo_student_and_lesson):
    lesson_id = created_solo_student_and_lesson["id"]
    post_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-23",
        "new_date": "2026-12-24",
        "new_time_start": "13:00:00",
        "new_time_end": "14:00:00"
    })

    assert post_response.status_code == 422, post_response.text

async def test_create_transfer_rejects_duplicate(teacher_client, created_solo_student_and_lesson):
    lesson_id = created_solo_student_and_lesson["id"]
    first_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-23",
        "new_time_start": "12:00:00",
        "new_time_end": "13:00:00"
    })

    assert first_response.status_code == 201, first_response.text

    second_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-23",
        "new_time_start": "14:00:00",
        "new_time_end": "15:00:00"
    })

    assert second_response.status_code == 409, second_response.text

async def test_create_transfer_rejects_no_changes(teacher_client, created_solo_student_and_lesson):
    lesson_id = created_solo_student_and_lesson["id"]
    first_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-22",
        "new_time_start": "12:00:00",
        "new_time_end": "13:00:00"
    })

    assert first_response.status_code == 422, first_response.text

async def test_create_transfer_rejects_completed_lesson(teacher_client, created_solo_student_and_lesson):
    lesson_id = created_solo_student_and_lesson["id"]
    student_id = created_solo_student_and_lesson["student_id"]

    lesson_log_response = await teacher_client.post("/lesson-logs/", json={
        "student_id": student_id,
        "lesson_id": lesson_id,
        "lesson_log_date": "2026-12-22"
    })

    assert lesson_log_response.status_code == 201, lesson_log_response.text

    transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-23",
        "new_time_start": "12:00:00",
        "new_time_end": "13:00:00"
    })

    assert transfer_response.status_code == 409, transfer_response.text

async def test_create_transfer_rejects_overlap_with_scheduled_lesson(created_solo_student_and_many_lessons, teacher_client):
    lesson_for_transfer_id = created_solo_student_and_many_lessons[0]["id"]
    transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_for_transfer_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-24",
        "new_time_start": "12:00:00",
        "new_time_end": "13:00:00"
    })

    assert transfer_response.status_code == 409, transfer_response.text

async def test_create_transfer_rejects_overlap_with_transferred_lesson(created_solo_student_and_many_lessons, teacher_client):
    first_lesson_for_transfer_id = created_solo_student_and_many_lessons[0]["id"]
    second_lesson_for_transfer_id = created_solo_student_and_many_lessons[1]["id"]
    first_transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": first_lesson_for_transfer_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-24",
        "new_time_start": "13:00:00",
        "new_time_end": "14:00:00"
    })

    assert first_transfer_response.status_code == 201, first_transfer_response.text

    second_transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": second_lesson_for_transfer_id,
        "old_date": "2026-12-24",
        "new_date": "2026-12-24",
        "new_time_start": "13:00:00",
        "new_time_end": "14:00:00"
    })

    assert second_transfer_response.status_code == 409, second_transfer_response.text

async def test_create_transfer_allows_overlap_with_cancelled_lesson(created_solo_student_and_many_lessons, teacher_client):
    first_lesson_for_transfer_id = created_solo_student_and_many_lessons[0]["id"]
    second_lesson_for_transfer_id = created_solo_student_and_many_lessons[1]["id"]
    cancelled_response = await teacher_client.post("/cancelled-lessons/", json={
        "lesson_id": second_lesson_for_transfer_id,
        "lesson_date": "2026-12-24"
    })

    assert cancelled_response.status_code == 201, cancelled_response.text

    second_transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": first_lesson_for_transfer_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-24",
        "new_time_start": "12:00:00",
        "new_time_end": "13:00:00"
    })

    assert second_transfer_response.status_code == 201, second_transfer_response.text

async def test_create_transfer_allows_overlap_with_transferred_from_lesson(created_solo_student_and_many_lessons, teacher_client):
    first_lesson_for_transfer_id = created_solo_student_and_many_lessons[0]["id"]
    second_lesson_for_transfer_id = created_solo_student_and_many_lessons[1]["id"]
    first_transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": second_lesson_for_transfer_id,
        "old_date": "2026-12-24",
        "new_date": "2026-12-25",
        "new_time_start": "12:00:00",
        "new_time_end": "13:00:00"
    })

    assert first_transfer_response.status_code == 201, first_transfer_response.text

    second_transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": first_lesson_for_transfer_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-24",
        "new_time_start": "12:00:00",
        "new_time_end": "13:00:00"
    })

    assert second_transfer_response.status_code == 201, second_transfer_response.text

async def test_create_transfer_allows_adjacent_lessons(created_solo_student_and_many_lessons, teacher_client):
    first_lesson_for_transfer_id = created_solo_student_and_many_lessons[0]["id"]
    transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": first_lesson_for_transfer_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-24",
        "new_time_start": "11:00:00",
        "new_time_end": "12:00:00"
    })

    assert transfer_response.status_code == 201, transfer_response.text

async def test_create_transfer_removes_existing_cancellation(created_solo_student_and_lesson, teacher_client):
    lesson_id = created_solo_student_and_lesson["id"]
    cancel_response = await teacher_client.post("/cancelled-lessons/", json={
        "lesson_id": lesson_id,
        "lesson_date": "2026-12-22"
    })

    assert cancel_response.status_code == 201, cancel_response.text
    cancel_id = cancel_response.json()["id"]

    transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-24",
        "new_time_start": "11:00:00",
        "new_time_end": "12:00:00"
    })

    assert transfer_response.status_code == 201, transfer_response.text
    get_response = await teacher_client.get(f"/cancelled-lessons/{cancel_id}")
    assert get_response.status_code == 404

async def test_failed_transfer_preserves_cancellation(created_solo_student_and_many_lessons, teacher_client):
    first_lesson_id = created_solo_student_and_many_lessons[0]["id"]
    cancel_response = await teacher_client.post("/cancelled-lessons/", json={
            "lesson_id": first_lesson_id,
            "lesson_date": "2026-12-22"
        })
    
    assert cancel_response.status_code == 201, cancel_response.text
    cancel_id = cancel_response.json()["id"]

    transfer_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": first_lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-24",
        "new_time_start": "12:00:00",
        "new_time_end": "13:00:00"
    })

    assert transfer_response.status_code == 409, transfer_response.text
    get_response = await teacher_client.get(f"/cancelled-lessons/{cancel_id}")
    assert get_response.status_code == 200

async def test_create_transfer_rejects_invalid_time_range(teacher_client, created_solo_student_and_lesson):
    lesson_id = created_solo_student_and_lesson["id"]
    first_response = await teacher_client.post("/transferred-lessons/", json={
        "lesson_id": lesson_id,
        "old_date": "2026-12-22",
        "new_date": "2026-12-22",
        "new_time_start": "14:00:00",
        "new_time_end": "13:00:00"
    })

    assert first_response.status_code == 422, first_response.text