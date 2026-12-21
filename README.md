# nilch

## This is a fork of the original project, which now appears to be unmaintained. I'll get on reviving it ASAP.

### Join the matrix room! [Link](https://matrix.to/#/!KLox7xvnQDOamLEPFU_42Jh2VCGPqq4GS2bswwAFPl8?via=matrix.org)
### Matrix room code: !KLox7xvnQDOamLEPFU_42Jh2VCGPqq4GS2bswwAFPl8

A not-for-profit-style search engine with no ads, no AI, and all DuckDuckGo bangs. See [nilch.xyz](https://nilch.xyz) and try it out! This domain is not yet live, give me just a bit and it'll be alive again!

nilch currently gets its results from other engines, however a new index and query engine is in the works.

## Code structure

You can find all frontend sources in `frontend/` and backend sources in `backend/`. The backend is a single Flask server containing the API, and the frontend is raw HTML/CSS/JS which calls the backend API with JS `fetch()`. Because of this separation, both can be run on completely different servers, or you could even run your own frontend locally and use the shared backend. It's also cheaper to run with my setup :)

You may need to tinker a little bit to set up your own instance, however I intend to very soon improve it to be easier.

## Donations

nilch runs in a not-for-profit-style manner. This means that it's able to operate without selling your data, serving you ads, or charging you money. Donations help out a ton, and I'll be setting them up very soon.

## License

This project is under the Mozilla Public License 2.0. See the `LICENSE` file for more information.
