# import requests

# GOOGLE_BOOKS_API = "https://www.googleapis.com/books/v1/volumes"

# def search_books(query, genre=None, max_results=5):
#     """
#     Cari buku di Google Books API.
#     """
#     if not query.strip():
#         return []

#     q = query
#     if genre:
#         q += f"+subject:{genre}"

#     params = {
#         "q": q,
#         "maxResults": max_results,
#         "printType": "books",
#         "langRestrict": "id"  # bahasa Indonesia, bisa dihapus kalau mau internasional
#     }

#     try:
#         res = requests.get(GOOGLE_BOOKS_API, params=params, timeout=10)
#         res.raise_for_status()
#         data = res.json()
#     except Exception as e:
#         print("Error saat memanggil Google Books API:", e)
#         return []

#     books = []
#     for item in data.get("items", []):
#         volume_info = item.get("volumeInfo", {})
#         books.append({
#             "title": volume_info.get("title", "Judul tidak tersedia"),
#             "authors": volume_info.get("authors", ["Penulis tidak tersedia"]),
#             "description": volume_info.get("description", ""),
#             "thumbnail": volume_info.get("imageLinks", {}).get("thumbnail", ""),
#             "infoLink": volume_info.get("infoLink", "#")
#         })
#     return books[:max_results]

import requests

GOOGLE_BOOKS_API = "https://www.googleapis.com/books/v1/volumes"


GENRE_MAPPING = {
    "Teknologi": "computers",
    "Pelajar": "education",
    "Non-Fiksi": "nonfiction",
    "Fiksi": "fiction",
    "Motivasi": "self-help"
}


def search_books(query, genre=None, max_results=5):
    """
    Cari buku di Google Books API dengan fallback strategy.
    """
    if not query or not query.strip():
        return []

    queries_to_try = []

    # 1️⃣ Query utama (LLM keyword)
    queries_to_try.append(query)

    # 2️⃣ Query + subject (jika genre valid)
    if genre and genre in GENRE_MAPPING:
        queries_to_try.append(f"{query} subject:{GENRE_MAPPING[genre]}")

    # 3️⃣ Query sederhana (fallback keras)
    queries_to_try.append(query.split(",")[0])

    for q in queries_to_try:
        params = {
            "q": q,
            "maxResults": max_results,
            "printType": "books"
            # ❌ langRestrict DIHAPUS (penting)
        }

        try:
            res = requests.get(GOOGLE_BOOKS_API, params=params, timeout=10)
            res.raise_for_status()
            data = res.json()
        except Exception as e:
            print("Error Google Books API:", e)
            continue

        items = data.get("items", [])
        if not items:
            continue

        books = []
        for item in items:
            volume_info = item.get("volumeInfo", {})
            books.append({
                "title": volume_info.get("title", "Judul tidak tersedia"),
                "authors": volume_info.get("authors", ["Penulis tidak tersedia"]),
                "description": volume_info.get("description", ""),
                "thumbnail": volume_info.get("imageLinks", {}).get("thumbnail", ""),
                "infoLink": volume_info.get("infoLink", "#")
            })

        if books:
            return books[:max_results]

    # Jika semua query gagal
    return []