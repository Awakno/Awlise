<img alt="Awlise: An awmazing API wrapper for Alise" src=".github/assets/banner.svg" width="100%" />

_This library **is not** affiliated with [Alise](https://alise.net/) in any way._

## What is "Alise" ?

Alise is a platform designed for managing bookings, reservations, and other administrative tasks for various establishments. It provides a web-based interface for users to interact with its services. Awlise aims to simplify and enhance the interaction with Alise's API by providing a Python-based wrapper.

## Installation

Install Awlise via pip:

```bash
pip install awlise
```

## Usage

```python
import asyncio
from awlise import (
    AuthenticationError, bookMeal, getBookings, getOperation, home, login_credentials,
)

async def main():
    try:
        session = await login_credentials(site_id="aes00000", username="user", password="password")
    except AuthenticationError as e:
        print("Login refused:", e)
        return

    info = await home(session)            # name, address, balance, children
    bookings = await getBookings(session) # one Booking per calendar day (ISO date, status)
    operations = await getOperation(session)

    day = next(b for b in bookings if b.status == "available")
    await bookMeal(session, day.identifier)               # book
    # await bookMeal(session, day.identifier, cancel=True) # cancel (use the identifier of a "reserved" day)

asyncio.run(main())
```

`Booking.status` is one of `available`, `reserved` (see `cancelable`), `non-reservable` or `past`.

## Implementations

You're currently on the `index` branch.

Since we're implementing this library in different programming languages, we have a branch for each of them.

| [JS/TS](https://github.com/LiterateInk/Awlise/tree/js) | Rust | Python | Swift |
| :----------------------------------------------------: | :--: | :----: | :---: |
|                         Kotlin                         |  C#  |  Dart  |       |

## Contributing

We welcome contributions! Please refer to the [CONTRIBUTING.md](CONTRIBUTING.md) file for guidelines on how to contribute to this project.

## License

This project is licensed under the GPL-3.0 License - see the [LICENSE.md](LICENSE.md) file for details.
