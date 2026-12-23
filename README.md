# nilch

### Join the [matrix room](https://matrix.to/#/#nilch:matrix.org)!

A not-for-profit-style search engine with no ads, no AI, and all DuckDuckGo bangs. See [nilch.xyz](https://nilch.xyz) and try it out!

nilch currently gets its results from other engines, however a new index and query engine is planned.

## Code structure

You can find all frontend sources in `frontend/` and backend sources in `backend/`. The backend is a single Flask server containing the API, and the frontend is raw HTML/CSS/JS which calls the backend API with JS `fetch()`. Because of this separation, both can be run on completely different servers, or you could even run your own frontend locally and use the shared backend. It's also cheaper to run with my setup :)

You may need to tinker a little bit to set up your own instance, but in my testing it worked pretty much out of the box.

## How nilch operates

nilch runs in a not-for-profit-style manner. This means that it's able to operate without selling your data, serving you ads, or charging you money. I haven't set up any donations yet, but that's on my nilch to-do list.

## License

This project is under the Mozilla Public License 2.0. See the `LICENSE` file for more information.

## Contact us

Hey, it's me, Overtankare—the current maintainer of nilch and owner of nilch.xyz. If you would like to contact me, either hop in the matrix room linked above or send an email to overtankare@nilch.xyz
I'll try to get back to you within a couple of days.


# Cheers, nilchers :P
