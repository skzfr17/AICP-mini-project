import gradio as gr
from utils.google_books import search_books
from llm_model.llm_inference import extract_keywords, summarize_book

DEFAULT_COVER = "https://via.placeholder.com/120x180?text=No+Cover"

# ==========================
# Fungsi rekomendasi buku
# ==========================
def recommend_books(genre, user_prompt, max_results, use_summary):
    if not user_prompt or not user_prompt.strip():
        return (
            "<div style='padding:20px; text-align:center;'>"
            "<h3>⚠️ Input belum lengkap</h3>"
            "<p>Silakan masukkan tema atau kebutuhan membaca.</p>"
            "</div>"
        )

    # 1️⃣ Ambil keyword dari LLM
    keywords = extract_keywords(user_prompt)

    # 2️⃣ Gabungkan genre untuk query agar memengaruhi hasil
    queries = [f"{keywords} {genre}", f"{user_prompt} {genre}", f"{genre} books"]
    books = []
    used_query = ""

    for q in queries:
        if q:
            books = search_books(q, genre, max_results=max_results)
            if books:
                used_query = q
                break

    if not books:
        return (
            "<div style='padding:20px; text-align:center;'>"
            "<h3>❌ Buku tidak ditemukan</h3>"
            "<p>Coba gunakan kata kunci yang lebih umum.</p>"
            "</div>"
        )

    # 3️⃣ Header hasil
    html = f"""
    <div style="margin-bottom:15px; text-align:center;">
        <p><b>📌 Genre:</b> {genre}</p>
        <p><b>🔑 Kata kunci pencarian:</b> <i>{used_query}</i></p>
        <p><b>📚 Jumlah buku ditemukan:</b> {len(books)}</p>
        <hr>
    </div>
    """

    # 4️⃣ Render buku
    for b in books:
        title = b.get("title", "Judul tidak tersedia")
        authors = ", ".join(b.get("authors", ["Penulis tidak tersedia"]))
        description = b.get("description", "")
        cover = b.get("thumbnail") or DEFAULT_COVER
        link = b.get("infoLink", "#")

        if use_summary and description and len(description.split()) > 50:
            summary = summarize_book(description)
        elif description:
            summary = description[:220] + "..."
        else:
            summary = "Deskripsi tidak tersedia."

        html += f"""
        <div style="
            display:flex;
            gap:20px;
            border:1px solid #ddd;
            border-radius:12px;
            padding:16px;
            margin-bottom:16px;
            background:#fff;
            box-shadow:0 4px 12px rgba(0,0,0,0.08);
            transition: transform 0.2s;
        " onmouseover="this.style.transform='scale(1.02)';" onmouseout="this.style.transform='scale(1)';">
            <img src="{cover}" width="120" height="180"
                 style="object-fit:cover; border-radius:6px;" />

            <div style="flex:1;">
                <span style="
                    background:#eef;
                    padding:4px 10px;
                    border-radius:20px;
                    font-size:12px;
                    color:#333;
                ">{genre}</span>

                <h3 style="margin:8px 0 4px 0;">{title}</h3>
                <p style="margin:0 0 6px 0;"><b>Penulis:</b> {authors}</p>
                <p style="font-size:14px; line-height:1.5;">{summary}</p>
                <a href="{link}" target="_blank" style="color:#0066cc;">📖 Detail Buku</a>
            </div>
        </div>
        """

    return html

# ==========================
# GRADIO UI
# ==========================
with gr.Blocks(theme=gr.themes.Soft()) as demo:

    # ---------- LANDING PAGE ----------
    landing = gr.Column(visible=True)
    main_page = gr.Column(visible=False)

    with landing:
        gr.Markdown("""
        <div style='text-align:center; padding:40px;'>
            <h1>📚 Smart Book Recommendation</h1>
            <p style='font-size:16px; color:#555; max-width:600px; margin:auto;'>
            Sistem rekomendasi buku berbasis LLM & Google Books API. 
            Temukan buku sesuai kebutuhanmu dengan cepat dan akurat.
            </p>
        </div>
        """)
        btn_start = gr.Button("✨ Mulai Rekomendasi Buku")

    # ---------- MAIN PAGE ----------
    with main_page:
        gr.Markdown("## 🔍 Cari Rekomendasi Buku")

        with gr.Row():
            genre = gr.Dropdown(
                ["Fiksi", "Non-Fiksi", "Ekonomi & Pemerintahan", "Teknologi", "Self-Improvement"],
                label="📂 Genre Buku",
                value="Teknologi"
            )
            max_results = gr.Slider(
                minimum=3,
                maximum=10,
                value=5,
                step=1,
                label="📚 Jumlah Rekomendasi"
            )

        user_prompt = gr.Textbox(
            label="📝 Kebutuhan Membaca",
            placeholder="Contoh: saya ingin belajar pemrograman Python dari dasar",
            lines=2
        )

        use_summary = gr.Checkbox(
            value=True,
            label="🧠 Gunakan Ringkasan Otomatis (LLM)"
        )

        btn = gr.Button("🔍 Cari Rekomendasi Buku")
        output = gr.HTML()

        # Tombol kembali ke landing page
        btn_back = gr.Button("⬅️ Kembali ke Landing Page")

        btn.click(
            fn=recommend_books,
            inputs=[genre, user_prompt, max_results, use_summary],
            outputs=output,
            show_progress=True
        )

        btn_back.click(
            fn=lambda: (gr.update(visible=True), gr.update(visible=False)),
            outputs=[landing, main_page]
        )

    # Tombol landing -> main
    btn_start.click(
        fn=lambda: (gr.update(visible=False), gr.update(visible=True)),
        outputs=[landing, main_page]
    )

demo.launch(share=True)



# import gradio as gr
# from utils.google_books import search_books
# from llm_model.llm_inference import extract_keywords, summarize_book, chat_response

# DEFAULT_COVER = "https://via.placeholder.com/120x180?text=No+Cover"

# # =====================================================
# # RENDER: KARTU BUKU (REUSABLE)
# # =====================================================
# def render_book_card(book, use_summary=True):
#     title = book.get("title", "Judul tidak tersedia")
#     authors = ", ".join(book.get("authors", ["Penulis tidak tersedia"]))
#     desc = book.get("description", "")
#     cover = book.get("thumbnail") or DEFAULT_COVER
#     link = book.get("infoLink", "#")

#     if use_summary and desc and len(desc.split()) > 50:
#         summary = summarize_book(desc)
#     elif desc:
#         summary = desc[:220] + "..."
#     else:
#         summary = "Deskripsi tidak tersedia."

#     return f"""
#     <div style="
#         display:flex;
#         gap:16px;
#         border:1px solid #ddd;
#         border-radius:12px;
#         padding:16px;
#         margin-bottom:16px;
#         background:#fff;
#     ">
#         <img src="{cover}" width="120" height="180"
#              style="object-fit:cover; border-radius:6px;" />
#         <div>
#             <h3 style="margin:0 0 6px 0;">{title}</h3>
#             <p><b>Penulis:</b> {authors}</p>
#             <p style="font-size:14px; line-height:1.5;">{summary}</p>
#             <a href="{link}" target="_blank">📖 Detail Buku</a>
#         </div>
#     </div>
#     """

# # =====================================================
# # MODE 1: RENDER REKOMENDASI LANGSUNG
# # =====================================================
# def render_books_direct(books, genre, used_query, use_summary):
#     if not books:
#         return "<p>❌ Buku tidak ditemukan.</p>"

#     html = f"""
#     <div style="margin-bottom:15px;">
#         <p><b>Genre:</b> {genre}</p>
#         <p><b>Kata kunci:</b> <i>{used_query}</i></p>
#         <p><b>Jumlah buku:</b> {len(books)}</p>
#         <hr>
#     </div>
#     """

#     for book in books:
#         html += render_book_card(book, use_summary)

#     return html

# # =====================================================
# # MODE 2: RENDER CHAT (TANPA GENRE & JUMLAH)
# # =====================================================
# def render_books_chat(books):
#     if not books:
#         return "<p>📭 Aku belum menemukan buku yang cocok.</p>"

#     html = "<h3>📚 Rekomendasi untukmu</h3>"

#     for book in books:
#         html += render_book_card(book, use_summary=True)

#     return html

# # =====================================================
# # MODE 1: LOGIKA REKOMENDASI LANGSUNG
# # =====================================================
# def recommend_direct(genre, user_prompt, max_results, use_summary):
#     if not user_prompt or not user_prompt.strip():
#         return "<p>⚠️ Masukkan kebutuhan membaca.</p>"

#     keywords = extract_keywords(user_prompt)

#     queries = [
#         keywords,
#         user_prompt,
#         f"{genre} books"
#     ]

#     books = []
#     used_query = ""

#     for q in queries:
#         if q:
#             books = search_books(q, genre, max_results)
#             if books:
#                 used_query = q
#                 break

#     return render_books_direct(books, genre, used_query, use_summary)

# # =====================================================
# # MODE 2: CHAT & CURHAT (FLAN-T5 FRIENDLY)
# # =====================================================
# def chat_and_recommend(message, history, max_results_chat):
#     if not message or not message.strip():
#         return history, ""

#     history = history or []

#     # 🔹 Respon LLM
#     bot_reply = chat_response(message, max_new_tokens=32)
#     history.append((message, bot_reply))

#     # 🔹 Cari buku berdasarkan keyword
#     keywords = extract_keywords(message)
#     books = search_books(
#         query=keywords,
#         genre=None,
#         max_results=int(max_results_chat)
#     )
#     books_html = render_books_chat(books)

#     return history, books_html

# # =====================================================
# # GRADIO UI
# # =====================================================
# with gr.Blocks(theme=gr.themes.Soft()) as demo:

#     landing = gr.Column(visible=True)
#     direct_page = gr.Column(visible=False)
#     chat_page = gr.Column(visible=False)

#     # ---------- LANDING ----------
#     with landing:
#         gr.Markdown("""
#         # 📚 Smart Book Recommendation System
#         _Pilih cara mendapatkan rekomendasi buku_
#         """)
#         btn_direct = gr.Button("📚 Rekomendasi Langsung")
#         btn_chat = gr.Button("💬 Chat & Curhat")

#     # ---------- DIRECT PAGE ----------
#     with direct_page:
#         gr.Markdown("## 📚 Rekomendasi Buku Langsung")

#         genre = gr.Dropdown(
#             ["Fiksi", "Non-Fiksi", "Pelajar", "Teknologi", "Motivasi"],
#             value="Teknologi",
#             label="Genre"
#         )

#         max_results = gr.Slider(3, 10, value=5, step=1, label="Jumlah Buku")
#         user_prompt = gr.Textbox(lines=2, label="Kebutuhan Membaca")
#         use_summary = gr.Checkbox(True, label="Gunakan Ringkasan Otomatis")

#         btn_search = gr.Button("🔍 Cari Buku")
#         output_direct = gr.HTML()
#         btn_back1 = gr.Button("⬅️ Kembali")

#         btn_search.click(
#             recommend_direct,
#             inputs=[genre, user_prompt, max_results, use_summary],
#             outputs=output_direct
#         )

#     # ---------- CHAT PAGE ----------
#     with chat_page:
#         gr.Markdown("## 💬 Chat & Curhat")

#         chatbot = gr.Chatbot(height=300)
#         msg = gr.Textbox(
#             placeholder="Ceritakan apa yang kamu rasakan...",
#             label="Pesan"
#         )
#         max_results_chat = gr.Slider(1, 10, value=4, step=1, label="Jumlah Buku Rekomendasi")
#         book_output = gr.HTML()
#         btn_back2 = gr.Button("⬅️ Kembali")

#         msg.submit(
#             chat_and_recommend,
#             inputs=[msg, chatbot, max_results_chat],
#             outputs=[chatbot, book_output]
#         )

#     # ---------- NAVIGATION ----------
#     btn_direct.click(
#         fn=lambda: (
#             gr.update(visible=False),
#             gr.update(visible=True),
#             gr.update(visible=False)
#         ),
#         outputs=[landing, direct_page, chat_page]
#     )

#     btn_chat.click(
#         fn=lambda: (
#             gr.update(visible=False),
#             gr.update(visible=False),
#             gr.update(visible=True)
#         ),
#         outputs=[landing, direct_page, chat_page]
#     )

#     btn_back1.click(
#         fn=lambda: (
#             gr.update(visible=True),
#             gr.update(visible=False),
#             gr.update(visible=False)
#         ),
#         outputs=[landing, direct_page, chat_page]
#     )

#     btn_back2.click(
#         fn=lambda: (
#             gr.update(visible=True),
#             gr.update(visible=False),
#             gr.update(visible=False)
#         ),
#         outputs=[landing, direct_page, chat_page]
#     )

# demo.launch(share=True)

# import gradio as gr
# from utils.google_books import search_books
# from llm_model.llm_inference import (
#     extract_keywords,
#     summarize_book,
#     analyze_user_story
# )

# DEFAULT_COVER = "https://via.placeholder.com/120x180?text=No+Cover"

# # =====================================================
# # CORE LOGIC
# # =====================================================
# def generate_book_html(books, used_query, use_summary):
#     html = f"""
#     <div style="margin-bottom:15px;">
#         <p><b>🔑 Kata kunci:</b> <i>{used_query}</i></p>
#         <p><b>📚 Jumlah buku:</b> {len(books)}</p>
#         <hr>
#     </div>
#     """

#     for b in books:
#         title = b.get("title", "Judul tidak tersedia")
#         authors = ", ".join(b.get("authors", ["Penulis tidak tersedia"]))
#         description = b.get("description", "")
#         cover = b.get("thumbnail") or DEFAULT_COVER
#         link = b.get("infoLink", "#")

#         if use_summary and description and len(description.split()) > 50:
#             summary = summarize_book(description)
#         elif description:
#             summary = description[:220] + "..."
#         else:
#             summary = "Deskripsi tidak tersedia."

#         html += f"""
#         <div style="
#             display:flex;
#             gap:18px;
#             border:1px solid #ddd;
#             border-radius:12px;
#             padding:16px;
#             margin-bottom:16px;
#             background:#ffffff;
#             box-shadow:0 2px 6px rgba(0,0,0,0.05);
#         ">
#             <img src="{cover}" width="120" height="180"
#                  style="object-fit:cover; border-radius:6px;" />

#             <div style="flex:1;">
#                 <h3 style="margin:0 0 6px 0;">{title}</h3>
#                 <p><b>Penulis:</b> {authors}</p>
#                 <p style="font-size:14px; line-height:1.5;">{summary}</p>
#                 <a href="{link}" target="_blank">📖 Detail Buku</a>
#             </div>
#         </div>
#         """

#     return html


# def run_recommendation(genre, reading_need, max_results, use_summary):
#     keywords = extract_keywords(reading_need)

#     queries = [
#         keywords,
#         reading_need,
#         f"{genre} books" if genre else None
#     ]

#     books = []
#     used_query = ""

#     for q in queries:
#         if q:
#             books = search_books(q, genre or "", max_results)
#             if books:
#                 used_query = q
#                 break

#     if not books:
#         return """
#         <div style='padding:20px;'>
#             <h3>❌ Buku tidak ditemukan</h3>
#             <p>Coba gunakan kata kunci yang lebih umum.</p>
#         </div>
#         """

#     return generate_book_html(books, used_query, use_summary)

# # =====================================================
# # MODE 1: DIRECT RECOMMENDATION
# # =====================================================
# def recommend_direct(genre, prompt, max_results, use_summary):
#     if not prompt.strip():
#         return "<p>⚠️ Masukkan kebutuhan membaca.</p>"

#     return run_recommendation(
#         genre=genre,
#         reading_need=prompt,
#         max_results=max_results,
#         use_summary=use_summary
#     )

# # =====================================================
# # MODE 2: CHATBOT
# # =====================================================
# def chat_handler(message, history, max_results, use_summary):
#     if not message.strip():
#         return history, ""

#     history = history or []

#     reading_need = analyze_user_story(message)

#     bot_text = (
#         "Aku memahami ceritamu 🤍\n\n"
#         "Dari ceritamu, aku menangkap kebutuhan bacaan seperti ini:\n\n"
#         f"📌 **{reading_need}**\n\n"
#         "Aku akan mencarikan buku yang cocok untukmu 📚"
#     )

#     history.append((message, bot_text))

#     books_html = run_recommendation(
#         genre=None,
#         reading_need=reading_need,
#         max_results=max_results,
#         use_summary=use_summary
#     )

#     return history, books_html

# # =====================================================
# # UI
# # =====================================================
# with gr.Blocks(theme=gr.themes.Soft()) as demo:

#     # ---------- LANDING ----------
#     landing = gr.Column(visible=True)
#     with landing:
#         gr.Markdown("""
#         # 📚 Smart Book Recommendation System
#         ### Sistem Rekomendasi Buku Berbasis LLM
#         _Pilih cara terbaik untuk menemukan bacaanmu_
#         """)

#         btn_direct = gr.Button("🔍 Rekomendasi Langsung")
#         btn_chat = gr.Button("💬 Curhat & Chat Rekomendasi")

#     # ---------- MAIN ----------
#     main_app = gr.Column(visible=False)
#     with main_app:
#         with gr.Tabs():

#             # ===== TAB 1 =====
#             with gr.Tab("🔍 Rekomendasi Langsung"):
#                 genre = gr.Dropdown(
#                     ["Fiksi", "Non-Fiksi", "Pelajar", "Teknologi", "Motivasi"],
#                     value="Teknologi",
#                     label="Genre"
#                 )

#                 prompt = gr.Textbox(
#                     label="Kebutuhan Membaca",
#                     placeholder="Contoh: belajar Python dari dasar",
#                     lines=2
#                 )

#                 max_r = gr.Slider(3, 10, 5, step=1, label="Jumlah Buku")
#                 summary = gr.Checkbox(True, label="Gunakan Ringkasan LLM")

#                 btn = gr.Button("Cari Buku")
#                 output = gr.HTML()

#                 btn.click(
#                     recommend_direct,
#                     inputs=[genre, prompt, max_r, summary],
#                     outputs=output
#                 )

#             # ===== TAB 2 =====
#             with gr.Tab("💬 Curhat & Chat"):
#                 chatbot = gr.Chatbot(label="Konsultasi Membaca")
#                 chat_output = gr.HTML()

#                 msg = gr.Textbox(
#                     placeholder="Ceritakan apa yang sedang kamu alami...",
#                     label="Pesan"
#                 )

#                 max_c = gr.Slider(3, 10, 5, step=1, label="Jumlah Buku")
#                 sum_c = gr.Checkbox(True, label="Gunakan Ringkasan LLM")

#                 msg.submit(
#                     chat_handler,
#                     inputs=[msg, chatbot, max_c, sum_c],
#                     outputs=[chatbot, chat_output]
#                 )

#     # ---------- NAVIGATION ----------
#     btn_direct.click(
#         lambda: (gr.update(visible=False), gr.update(visible=True)),
#         outputs=[landing, main_app]
#     )

#     btn_chat.click(
#         lambda: (gr.update(visible=False), gr.update(visible=True)),
#         outputs=[landing, main_app]
#     )

# demo.launch(share=True)