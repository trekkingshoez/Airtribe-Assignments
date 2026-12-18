## How to run

```bash
python -m venv venv \&\& source venv/bin/activate   # optional
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The API is served at `http://127.0.0.1:8000/api/`. Request logs (`METHOD path - status - duration`) print in the terminal for every request.

## Endpoints

### Events

|Method|URL|Description|
|-|-|-|
|GET|`/api/events/`|List events. Filters: `?status=upcoming`, `?venue=bangalore` (case-insensitive partial match)|
|POST|`/api/events/`|Create an event|
|GET|`/api/events/{id}/`|Retrieve an event (includes `reservations\_count` of confirmed bookings)|
|PUT / PATCH|`/api/events/{id}/`|Update an event (`available\_seats` may not exceed `total\_seats`)|
|DELETE|`/api/events/{id}/`|Delete an event|

### Reservations

|Method|URL|Description|
|-|-|-|
|GET|`/api/reservations/`|List reservations. Filter: `?event\_id=1`|
|POST|`/api/reservations/`|Reserve seats. Deducts from the event's `available\_seats`. Returns 400 if overbooked or the event is completed/cancelled|
|GET|`/api/reservations/{id}/`|Retrieve a reservation|
|PUT / PATCH / DELETE|`/api/reservations/{id}/`|Standard ModelViewSet routes|
|POST|`/api/reservations/{id}/cancel/`|Cancel a reservation and restore its seats. Returns 400 if already cancelled|





The serializer's `validate()` checks availability before anything is written, so two simultaneous requests for the last seat could both pass validation and oversell the event. `create()` therefore re-fetches the event under a row lock and checks availability again before deducting. Cancellation uses the same pattern so restoring seats and marking the reservation cancelled succeed or fail together, and a double-cancel cannot restore seats twice.

&#x09;

