# Test Report

Generated on 2026-12-13 by running the suites below. Re-generate with the commands shown.

## Backend: pytest (`cd backend && pytest -v --cov=app`)

**76 tests passed · 99% line coverage**. HTML coverage report: [`backend-coverage/index.html`](backend-coverage/index.html)

```
============================= test session starts ==============================
    platform linux -- Python 3.13.18, pytest-9.1.1, pluggy-1.6.0 -- /usr/local/bin/python
    rootdir: backend
    configfile: pytest.ini
    testpaths: tests
    plugins: anyio-4.15.1, platformdirs-4.13.5, cov-7.1.0
    collecting ... collected 76 items
    
    tests/test_auth.py::TestRegister::test_register_returns_token_and_user PASSED [  1%]
    tests/test_auth.py::TestRegister::test_email_is_normalised_to_lowercase PASSED [  2%]
    tests/test_auth.py::TestRegister::test_duplicate_email_is_rejected PASSED [  3%]
    tests/test_auth.py::TestRegister::test_short_password_is_rejected PASSED [  5%]
    tests/test_auth.py::TestRegister::test_invalid_email_is_rejected PASSED  [  6%]
    tests/test_auth.py::TestRegister::test_configured_admin_email_gets_admin_role PASSED [  7%]
    tests/test_auth.py::TestLogin::test_login_with_valid_credentials PASSED  [  9%]
    tests/test_auth.py::TestLogin::test_login_with_wrong_password PASSED     [ 10%]
    tests/test_auth.py::TestLogin::test_login_with_unknown_email PASSED      [ 11%]
    tests/test_auth.py::TestProtection::test_me_requires_a_token PASSED      [ 13%]
    tests/test_auth.py::TestProtection::test_me_rejects_a_garbage_token PASSED [ 14%]
    tests/test_auth.py::TestProtection::test_me_returns_current_user PASSED  [ 15%]
    tests/test_bookings.py::TestBook::test_booking_decreases_seats_and_returns_record PASSED [ 17%]
    tests/test_bookings.py::TestBook::test_can_book_exactly_all_remaining_seats PASSED [ 18%]
    tests/test_bookings.py::TestBook::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[0] PASSED [ 19%]
    tests/test_bookings.py::TestBook::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[-1] PASSED [ 21%]
    tests/test_bookings.py::TestBook::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[1.5] PASSED [ 22%]
    tests/test_bookings.py::TestBook::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[2] PASSED [ 23%]
    tests/test_bookings.py::TestBook::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[None] PASSED [ 25%]
    tests/test_bookings.py::TestBook::test_invalid_ticket_counts_are_rejected_and_seats_unchanged[True] PASSED [ 26%]
    tests/test_bookings.py::TestBook::test_more_tickets_than_seats_is_rejected_and_seats_unchanged PASSED [ 27%]
    tests/test_bookings.py::TestBook::test_sold_out_event_cannot_be_booked PASSED [ 28%]
    tests/test_bookings.py::TestBook::test_past_event_cannot_be_booked PASSED [ 30%]
    tests/test_bookings.py::TestBook::test_booking_missing_event_returns_404 PASSED [ 31%]
    tests/test_bookings.py::TestBook::test_booking_requires_authentication PASSED [ 32%]
    tests/test_bookings.py::TestBook::test_total_uses_price_at_time_of_booking PASSED [ 34%]
    tests/test_bookings.py::TestMyBookings::test_lists_only_my_bookings_newest_first PASSED [ 35%]
    tests/test_bookings.py::TestMyBookings::test_my_bookings_include_event_details_and_cancellable_flag PASSED [ 36%]
    tests/test_bookings.py::TestMyBookings::test_my_bookings_requires_auth PASSED [ 38%]
    tests/test_bookings.py::test_booking_cannot_oversell_when_seats_change_underneath PASSED [ 39%]
    tests/test_bookings.py::test_event_starting_now_counts_as_started PASSED [ 40%]
    tests/test_cancellation.py::test_owner_can_cancel_and_seats_are_returned PASSED [ 42%]
    tests/test_cancellation.py::test_cannot_cancel_twice PASSED              [ 43%]
    tests/test_cancellation.py::test_other_user_cannot_cancel PASSED         [ 44%]
    tests/test_cancellation.py::test_admin_cannot_cancel_someone_elses_booking PASSED [ 46%]
    tests/test_cancellation.py::test_cannot_cancel_after_event_started PASSED [ 47%]
    tests/test_cancellation.py::test_cancel_missing_booking_returns_404 PASSED [ 48%]
    tests/test_cancellation.py::test_cancel_requires_auth PASSED             [ 50%]
    tests/test_cancellation.py::test_stale_double_cancel_does_not_return_seats_twice PASSED [ 51%]
    tests/test_events.py::TestCreateEvent::test_admin_can_create_event PASSED [ 52%]
    tests/test_events.py::TestCreateEvent::test_non_admin_cannot_create_event PASSED [ 53%]
    tests/test_events.py::TestCreateEvent::test_anonymous_cannot_create_event PASSED [ 55%]
    tests/test_events.py::TestCreateEvent::test_duplicate_event_code_is_rejected PASSED [ 56%]
    tests/test_events.py::TestCreateEvent::test_event_code_uniqueness_ignores_case_and_spaces PASSED [ 57%]
    tests/test_events.py::TestCreateEvent::test_unknown_category_is_rejected PASSED [ 59%]
    tests/test_events.py::TestCreateEvent::test_negative_price_is_rejected PASSED [ 60%]
    tests/test_events.py::TestCreateEvent::test_negative_seats_are_rejected PASSED [ 61%]
    tests/test_events.py::TestCreateEvent::test_missing_fields_are_rejected PASSED [ 63%]
    tests/test_events.py::TestListEvents::test_list_requires_authentication PASSED [ 64%]
    tests/test_events.py::TestListEvents::test_lists_only_upcoming_events_sorted_by_date PASSED [ 65%]
    tests/test_events.py::TestUpdateEvent::test_admin_can_update_event PASSED [ 67%]
    tests/test_events.py::TestUpdateEvent::test_update_to_existing_code_is_rejected PASSED [ 68%]
    tests/test_events.py::TestUpdateEvent::test_update_keeping_own_code_is_allowed PASSED [ 69%]
    tests/test_events.py::TestUpdateEvent::test_non_admin_cannot_update PASSED [ 71%]
    tests/test_events.py::TestUpdateEvent::test_update_missing_event_returns_404 PASSED [ 72%]
    tests/test_events.py::TestDeleteEvent::test_admin_can_delete_event PASSED [ 73%]
    tests/test_events.py::TestDeleteEvent::test_non_admin_cannot_delete PASSED [ 75%]
    tests/test_events.py::TestDeleteEvent::test_delete_missing_event_returns_404 PASSED [ 76%]
    tests/test_events.py::TestAddSeats::test_admin_can_add_seats PASSED      [ 77%]
    tests/test_events.py::TestAddSeats::test_non_admin_cannot_add_seats PASSED [ 78%]
    tests/test_events.py::TestAddSeats::test_zero_or_negative_seats_rejected PASSED [ 80%]
    tests/test_events.py::TestAddSeats::test_add_seats_to_missing_event_returns_404 PASSED [ 81%]
    tests/test_health.py::test_health_endpoint_reports_ok PASSED             [ 82%]
    tests/test_search.py::test_search_requires_auth PASSED                   [ 84%]
    tests/test_search.py::test_no_filters_returns_all_upcoming PASSED        [ 85%]
    tests/test_search.py::test_by_name_is_partial_and_case_insensitive PASSED [ 86%]
    tests/test_search.py::test_by_venue PASSED                               [ 88%]
    tests/test_search.py::test_by_category PASSED                            [ 89%]
    tests/test_search.py::test_by_price_range PASSED                         [ 90%]
    tests/test_search.py::test_by_date_range PASSED                          [ 92%]
    tests/test_search.py::test_filters_combine PASSED                        [ 93%]
    tests/test_search.py::test_free_text_query_matches_name_venue_or_code PASSED [ 94%]
    tests/test_search.py::test_inverted_price_range_is_rejected PASSED       [ 96%]
    tests/test_search.py::test_inverted_date_range_is_rejected PASSED        [ 97%]
    tests/test_search.py::test_unknown_category_is_rejected PASSED           [ 98%]
    tests/test_seed.py::test_seed_is_idempotent PASSED                       [100%]
    
    ================================ tests coverage ================================
    _______________ coverage: platform linux, python 3.13.18-final-0 _______________
    
    Name                              Stmts   Miss  Cover
    -----------------------------------------------------
    app/__init__.py                       0      0   100%
    app/config.py                        15      2    87%
    app/database.py                      19      0   100%
    app/deps.py                          24      0   100%
    app/errors.py                        15      0   100%
    app/main.py                          37      0   100%
    app/models.py                        48      0   100%
    app/routers/__init__.py               6      0   100%
    app/routers/auth.py                  22      0   100%
    app/routers/bookings.py              19      0   100%
    app/routers/events.py                29      0   100%
    app/schemas.py                      132      3    98%
    app/security.py                      19      0   100%
    app/seed.py                          26      0   100%
    app/services/__init__.py              0      0   100%
    app/services/auth_service.py         25      0   100%
    app/services/booking_service.py      47      1    98%
    app/services/event_service.py        70      1    99%
    -----------------------------------------------------
    TOTAL                               553      7    99%
    Coverage HTML written to dir ../docs/test-report/backend-coverage
    ============================== 76 passed in 5.30s ==============================
```

## Frontend: Vitest (`cd frontend && npm test`)

**14 tests passed**

```
RUN  v5.1.2 frontend

 ✓ src/__tests__/BookingModal.test.jsx > updates the total as tickets change and confirms with the count 96ms
 ✓ src/__tests__/BookingModal.test.jsx > does not allow more tickets than seats available 29ms
 ✓ src/__tests__/BookingModal.test.jsx > shows the server error when booking fails 17ms
 ✓ src/__tests__/EventCard.test.jsx > enables Book for an upcoming event with seats and calls onBook 73ms
 ✓ src/__tests__/EventCard.test.jsx > disables Book when sold out 6ms
 ✓ src/__tests__/EventCard.test.jsx > disables Book when the event has started 5ms
 ✓ src/__tests__/EventCard.test.jsx > shows admin controls only for admins 10ms
 ✓ src/__tests__/format.test.js > eventStatus > is bookable when upcoming with seats 2ms
 ✓ src/__tests__/format.test.js > eventStatus > is not bookable when sold out 0ms
 ✓ src/__tests__/format.test.js > eventStatus > is not bookable once started 0ms
 ✓ src/__tests__/format.test.js > eventStatus > flags few seats left 0ms
 ✓ src/__tests__/format.test.js > formatting > shows Free for zero price 0ms
 ✓ src/__tests__/format.test.js > formatting > formats rupees 1ms
 ✓ src/__tests__/format.test.js > formatting > round-trips datetime-local values 0ms

 Test Files  3 passed (3)
      Tests  14 passed (14)
   Start at  14:48:00
   Duration  1.96s (environment 64%, tests 14%, setup 11%, import 9%, transform 2%, worker 1%)
```
