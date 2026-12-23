import requests
from ddgs import DDGS
import json
import re
from flask import Flask, jsonify, request, render_template, send_file
from flask_cors import CORS

WIKIPEDIA_API_HEADERS = {
        "User-Agent": "nilch/1.0 (overtankare@nilch.xyz)"
}

DDG_API_HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
}

engines = ["auto", "google", "bing", "mojeek", "brave", "duckduckgo", "startpage", "yandex", "yahoo"]

recent_searches = []

# Returns results
def add_recent_search(query: str, safe_search: str, is_videos: str, page: int, language: str, backend: str, results):
    recent_searches.append({
        "query": query,
        "safe": safe_search,
        "is_videos": is_videos,
        "page": page,
        "language": language,
        "backend": backend,
        "results": results
    })
    if (len(recent_searches) >= 20):
        recent_searches.pop(0)
    return results

# Returns None if not in cache, otherwise search results
def check_for_recent_search(query: str, safe_search: str, is_videos: str, language: str, page: int, backend: str):
    criteria = {
        "query": query,
        "safe": safe_search,
        "is_videos": is_videos,
        "language": language,
        "page": page,
        "backend": backend
    }
    for search in recent_searches:
        match = all(
            search.get(key) == value 
            for key, value in criteria.items() 
            if key != "results"
        )
        if match:
            return search.get("results")
    return None

def get_web_results(query: str, safe_search: str, is_videos: str, page: int, language: str, backend: str):
    safe_search = "on" if safe_search == "strict" else "off"
    recent = check_for_recent_search(query, safe_search, is_videos, language, page, backend)
    if recent != None:
        return recent
    max_results = 10 + int(page) * 10
    try:
        if is_videos:
            #this doesn't work right now, as DDGS doesn't currently work with ddg. ddg is the only video backend.
            results = list(DDGS().videos(query=query, max_results=max_results, backend="duckduckgo", safesearch=safe_search))
            return add_recent_search(query, safe_search, is_videos, page, language, backend, results)
        else:
            try:
                results = list(DDGS().text(query=query, max_results=max_results, safesearch=safe_search, region=language, backend=backend))
            except Exception:
                results = []
            if not are_results_clean(results):
                for engine in engines:
                    if engine == backend:
                        continue
                    try:
                        results = list(DDGS().text(query=query, max_results=max_results, safesearch=safe_search, region=language, backend=engine))
                        if are_results_clean(results):
                            backend = engine
                            break
                    except Exception:
                        continue
            if not are_results_clean(results):
                results = []
        return add_recent_search(query, safe_search, is_videos, page, language, backend, results)

    except Exception:
        app.logger.exception("Text search failed")
        return []

def are_results_clean(results):
    return bool(results) and all(
        isinstance(result.get("href"), str)
        and not result.get("href", "").startswith("/go/v1")
        #this was far too strict, so commenting it out for now
        #and not "grokipedia.com" in result.get("href")
        for result in results)

def get_img_results(query: str, backend: str, safe_search: str):
    safe_search = "on" if safe_search == "strict" else "off"
    try:
        results = DDGS().images(query=query, max_results=200, backend=backend, safesearch=safe_search)
        return results
    except Exception:
        app.logger.exception("Image search failed")
        return []

def get_infobox(web_results, query):
    # Check if the user is trying to get a maths equation done
    expr_pattern = r'[+\-/*÷x()0-9.^ ]+'
    maths_patterns = [
        rf'^what is ({expr_pattern})$',
        rf'^solve ({expr_pattern})$',
        rf'^calc ({expr_pattern})$',
        rf'^calculate ({expr_pattern})$',
        rf'^({expr_pattern})$',
        rf'^({expr_pattern})=$',
    ]
    for pattern in maths_patterns:
        match = re.match(pattern, query, re.IGNORECASE)
        if match:
            equ = match.group(1).strip()
            equ = equ.replace("x", "*").replace("÷", "/").replace("^", "**")
            try:
                return {"infotype": "calc", "equ": equ, "result": str(eval(equ))}
            except Exception:
                return None
    # Check if the user is checking the definition of a word
    def_match0 = re.match(r'^what does ([a-zA-Z]+) mean$', query, re.IGNORECASE)
    def_match1 = re.match(r'^define ([a-zA-Z]+)$', query, re.IGNORECASE)
    word = None
    if (def_match0):
        word = def_match0.group(1)
    elif (def_match1):
        word = def_match1.group(1)
    if (word != None):
        # it's a definition, return Wiktionary definition
        url = "https://en.wiktionary.org/api/rest_v1/page/definition/" + word
        response = requests.get(url, headers = WIKIPEDIA_API_HEADERS)
        if response.status_code != 200:
            return None
        data = response.json()
        definition = None
        for d in data["en"][0]["definitions"]:
            if d["definition"] != "":
                definition = d["definition"]
                break
        return {"word": word,
                "type": data["en"][0]["partOfSpeech"],
                "definition": definition,
                "url": "https://en.wiktionary.org/wiki/" + word,
                "infotype": "definition"}
    # If one of the first 3 results are a wikipedia article, return the first page of the article
    for i in range(min(3, len(web_results))):
        if "wikipedia.org" in web_results[i]["href"]:
            formatted_title = web_results[i]["title"].split(" - Wikipedia")[0].replace(" ", "_")
            url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + formatted_title
            response = requests.get(url, headers=WIKIPEDIA_API_HEADERS)
            if response.status_code != 200:
                return None
            data = response.json()
            return {"title": data["title"],
                    "info": data["extract"],
                    "url": data["content_urls"]["desktop"]["page"],
                    "infotype": "wikipedia"}
    return None # No infobox

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

@app.route("/api/search")
def results():
    query = request.args.get("q")
    safe_search = request.args.get("safe")
    language = request.args.get("language")
    backend = request.args.get("engine", "auto")
    
    if (language == None):
        language = "en-GB"
    videos = True if request.args.get("videos") == "true" else False
    page = request.args.get("page")
    page = page if page != None else 0
    if (query == None):
        return "noquery"
    if (safe_search == None):
        safe_search = "strict"
    results = get_web_results(query, safe_search, videos, page, language, backend)
    if (results == None):
        return "noresults"
    if (not videos):
        infobox = get_infobox(results, query)
    else:
        infobox = None
    infobox = "null" if (infobox == None) else infobox
    return {
        "infobox": infobox,
        "results": results,
    }

@app.route("/api/images")
def images():
    query = request.args.get("q")
    backend = request.args.get("engine", "bing")
    safe_search = request.args.get("safe")
    if (query == None):
        return "noquery"
    if (safe_search == None):
        safe_search = "strict"
    results = get_img_results(query, backend, safe_search)
    if (results == None):
        return "noresults"
    return results

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)
