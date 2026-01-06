from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch
import re

# ===============================
# DEVICE
# ===============================
device = "cuda" if torch.cuda.is_available() else "cpu"

# ===============================
# MODEL A: KEYWORD EXTRACTION
# ===============================
KEYWORD_MODEL = "google/flan-t5-small"

kw_tokenizer = AutoTokenizer.from_pretrained(KEYWORD_MODEL)
kw_model = AutoModelForSeq2SeqLM.from_pretrained(KEYWORD_MODEL).to(device)

# ===============================
# MODEL B: SUMMARIZATION
# ===============================
SUMMARY_MODEL = "facebook/bart-large-cnn"

sum_tokenizer = AutoTokenizer.from_pretrained(SUMMARY_MODEL)
sum_model = AutoModelForSeq2SeqLM.from_pretrained(SUMMARY_MODEL).to(device)


# ===============================
# UTILITIES
# ===============================
def _clean_keywords(text: str) -> str:
    """
    Normalisasi keyword agar ramah Google Books
    """
    text = text.lower()
    text = re.sub(r"[^a-z0-9, ]", "", text)
    parts = [p.strip() for p in text.split(",") if len(p.strip()) > 2]
    return ", ".join(parts[:4])


# ===============================
# KEYWORD EXTRACTION
# ===============================
def extract_keywords(user_prompt: str, max_length: int = 40) -> str:
    """
    Ekstraksi 2–4 keyword Bahasa Inggris untuk pencarian buku
    """
    if not user_prompt or not user_prompt.strip():
        return ""

    prompt = f"""
You are a system that extracts search keywords for books.

Rules:
- Translate the request to English if needed
- Extract 2–4 short noun-based keywords
- No explanations
- Separate keywords with commas

User request:
"{user_prompt}"

Keywords:
"""

    inputs = kw_tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=512
    ).input_ids.to(device)

    try:
        outputs = kw_model.generate(
            inputs,
            max_length=max_length,
            num_beams=5,
            do_sample=False,
            eos_token_id=kw_tokenizer.eos_token_id
        )

        keywords = kw_tokenizer.decode(outputs[0], skip_special_tokens=True)
        keywords = _clean_keywords(keywords)

        return keywords if keywords else user_prompt

    except Exception:
        return user_prompt


# ===============================
# BOOK SUMMARIZATION
# ===============================
def summarize_book(description: str, max_length: int = 150) -> str:
    """
    Ringkasan deskripsi buku (2–3 kalimat, Bahasa Indonesia)
    Menggunakan model khusus summarization
    """
    if not description or not description.strip():
        return "Deskripsi tidak tersedia."

    # ⚠️ BART lebih stabil TANPA prompt panjang
    inputs = sum_tokenizer(
        description,
        return_tensors="pt",
        truncation=True,
        max_length=1024
    ).input_ids.to(device)

    try:
        outputs = sum_model.generate(
            inputs,
            max_length=max_length,
            min_length=60,
            num_beams=4,
            length_penalty=2.0,
            early_stopping=True
        )

        summary = sum_tokenizer.decode(outputs[0], skip_special_tokens=True)

        # Safety cleanup
        if len(summary.split()) < 20:
            return "Ringkasan tidak tersedia."

        return summary.strip()

    except Exception:
        return "Deskripsi tidak tersedia."

# from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
# import torch
# import re

# # ===============================
# # DEVICE
# # ===============================
# device = "cuda" if torch.cuda.is_available() else "cpu"

# # ===============================
# # MODEL A: FLAN-T5 SMALL (Keyword + Chat)
# # ===============================
# FLAN_MODEL = "google/flan-t5-small"
# flan_tokenizer = AutoTokenizer.from_pretrained(FLAN_MODEL)
# flan_model = AutoModelForSeq2SeqLM.from_pretrained(FLAN_MODEL).to(device)
# flan_model.eval()

# # ===============================
# # MODEL B: BART-LARGE-CNN (Summarization)
# # ===============================
# SUMMARY_MODEL = "facebook/bart-large-cnn"
# sum_tokenizer = AutoTokenizer.from_pretrained(SUMMARY_MODEL)
# sum_model = AutoModelForSeq2SeqLM.from_pretrained(SUMMARY_MODEL).to(device)
# sum_model.eval()

# # ===============================
# # UTILITIES
# # ===============================
# def _clean_keywords(text: str) -> str:
#     text = text.lower()
#     text = re.sub(r"[^a-z0-9, ]", "", text)
#     parts = []
#     for p in text.split(","):
#         p = p.strip()
#         if 3 <= len(p) <= 25 and p not in parts:
#             parts.append(p)
#     return ", ".join(parts[:4])

# # ===============================
# # KEYWORD EXTRACTION
# # ===============================
# def extract_keywords(user_prompt: str, max_length: int = 32) -> str:
#     if not user_prompt or not user_prompt.strip():
#         return ""
    
#     prompt = (
#         "Extract 2-4 short noun-based keywords from the request.\n"
#         "Output ONLY keywords separated by commas.\n"
#         "No explanations.\n\n"
#         f"Request: {user_prompt}\nKeywords:"
#     )
    
#     inputs = flan_tokenizer(prompt, return_tensors="pt", truncation=True, max_length=256).input_ids.to(device)
#     try:
#         with torch.no_grad():
#             outputs = flan_model.generate(
#                 inputs,
#                 max_length=max_length,
#                 num_beams=4,
#                 do_sample=False,
#                 early_stopping=True
#             )
#         raw = flan_tokenizer.decode(outputs[0], skip_special_tokens=True)
#         keywords = _clean_keywords(raw)
#         return keywords if keywords else _clean_keywords(user_prompt)
#     except Exception:
#         return _clean_keywords(user_prompt)

# ## ===============================
# # CHATBOT RESPONSE
# # ===============================
# def chat_response(user_message: str, max_new_tokens: int = 32) -> str:
#     """
#     Menghasilkan respons chatbot singkat dan empatik menggunakan Flan-T5 Small.
#     Selalu satu kalimat pendek, natural, dan ramah.
#     """
#     if not user_message or not user_message.strip():
#         return "Aku di sini mendengarkanmu 🤍"

#     prompt = (
#         "You are a friendly and empathetic chatbot.\n"
#         "Respond naturally to the user's message in one short sentence.\n"
#         "Do not add extra explanations.\n\n"
#         f"User: {user_message}\nResponse:"
#     )

#     try:
#         inputs = flan_tokenizer(
#             prompt,
#             return_tensors="pt",
#             truncation=True,
#             max_length=256
#         ).input_ids.to(device)

#         with torch.no_grad():
#             outputs = flan_model.generate(
#                 inputs,
#                 max_new_tokens=max_new_tokens,
#                 num_beams=4,
#                 do_sample=True,
#                 temperature=0.7,
#                 top_p=0.9,
#                 eos_token_id=flan_tokenizer.eos_token_id
#             )

#         response = flan_tokenizer.decode(outputs[0], skip_special_tokens=True).strip()

#         # fallback aman
#         if not response or len(response.split()) > 25:
#             return "Aku mendengarkanmu 🤍"

#         return response

#     except Exception:
#         return "Aku mendengarkanmu 🤍"


# # ===============================
# # BOOK SUMMARIZATION
# # ===============================
# def summarize_book(description: str, max_length: int = 140) -> str:
#     if not description or not description.strip():
#         return "Deskripsi tidak tersedia."
    
#     inputs = sum_tokenizer(description, return_tensors="pt", truncation=True, max_length=1024).input_ids.to(device)
#     try:
#         with torch.no_grad():
#             outputs = sum_model.generate(
#                 inputs,
#                 max_length=max_length,
#                 min_length=50,
#                 num_beams=4,
#                 length_penalty=2.0,
#                 early_stopping=True
#             )
#         summary = sum_tokenizer.decode(outputs[0], skip_special_tokens=True).strip()
#         if len(summary.split()) < 15:
#             return "Deskripsi tidak tersedia."
#         return summary
#     except Exception:
#         return "Deskripsi tidak tersedia."

# from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
# import torch
# import re

# # ===============================
# # DEVICE
# # ===============================
# device = "cuda" if torch.cuda.is_available() else "cpu"

# # ===============================
# # MODEL A: FLAN-T5 (CHAT + KEYWORDS)
# # ===============================
# FLAN_MODEL = "google/flan-t5-small"

# flan_tokenizer = AutoTokenizer.from_pretrained(FLAN_MODEL)
# flan_model = AutoModelForSeq2SeqLM.from_pretrained(FLAN_MODEL).to(device)

# # ===============================
# # MODEL B: SUMMARIZATION (BOOK)
# # ===============================
# SUMMARY_MODEL = "facebook/bart-large-cnn"

# sum_tokenizer = AutoTokenizer.from_pretrained(SUMMARY_MODEL)
# sum_model = AutoModelForSeq2SeqLM.from_pretrained(SUMMARY_MODEL).to(device)

# # ===============================
# # UTILITIES
# # ===============================
# def _clean_keywords(text: str, max_keywords: int = 5) -> str:
#     """
#     Bersihkan output model agar benar-benar keyword Google Books friendly
#     """
#     text = text.lower()
#     text = re.sub(r"[^a-z0-9, ]", "", text)

#     parts = [
#         p.strip()
#         for p in text.split(",")
#         if len(p.strip()) > 2
#     ]

#     return ", ".join(parts[:max_keywords])

# # ===============================
# # CHAT & CURHAT ANALYSIS
# # ===============================
# def analyze_user_story(user_story: str, max_length: int = 64) -> str:
#     """
#     Mengubah curhat user menjadi topik kebutuhan bacaan (keyword)
#     """
#     if not user_story or not user_story.strip():
#         return "self improvement, motivation"

#     prompt = f"""
# You are a reading therapist assistant.

# Analyze the user's personal story and infer emotional or psychological needs.

# Rules:
# - Use English
# - Use short noun-based topics
# - Do NOT repeat the story
# - Output ONLY 3 to 5 topics separated by commas
# - No explanations

# User story:
# {user_story}

# Topics:
# """

#     inputs = flan_tokenizer(
#         prompt,
#         return_tensors="pt",
#         truncation=True,
#         max_length=512
#     ).input_ids.to(device)

#     try:
#         outputs = flan_model.generate(
#             inputs,
#             max_length=max_length,
#             num_beams=5,
#             do_sample=False
#         )

#         raw_output = flan_tokenizer.decode(
#             outputs[0],
#             skip_special_tokens=True
#         )

#         # Ambil baris terakhir kalau model ngoceh
#         raw_output = raw_output.strip().split("\n")[-1]

#         keywords = _clean_keywords(raw_output)

#         if not keywords:
#             return "self confidence, emotional healing, motivation"

#         return keywords

#     except Exception:
#         return "self confidence, emotional healing, motivation"

# # ===============================
# # KEYWORD EXTRACTION (DIRECT MODE)
# # ===============================
# def extract_keywords(user_prompt: str, max_length: int = 40) -> str:
#     if not user_prompt or not user_prompt.strip():
#         return ""

#     prompt = f"""
# Extract book search keywords from the request.

# Rules:
# - Translate to English if needed
# - Use short noun-based keywords
# - Output ONLY keywords separated by commas
# - No explanations

# Request:
# {user_prompt}

# Keywords:
# """

#     inputs = flan_tokenizer(
#         prompt,
#         return_tensors="pt",
#         truncation=True,
#         max_length=512
#     ).input_ids.to(device)

#     try:
#         outputs = flan_model.generate(
#             inputs,
#             max_length=max_length,
#             num_beams=5,
#             do_sample=False
#         )

#         raw_output = flan_tokenizer.decode(
#             outputs[0],
#             skip_special_tokens=True
#         )

#         raw_output = raw_output.strip().split("\n")[-1]

#         keywords = _clean_keywords(raw_output)

#         return keywords if keywords else user_prompt

#     except Exception:
#         return user_prompt

# # ===============================
# # BOOK SUMMARIZATION
# # ===============================
# def summarize_book(description: str, max_length: int = 150) -> str:
#     if not description or not description.strip():
#         return "Deskripsi tidak tersedia."

#     inputs = sum_tokenizer(
#         description,
#         return_tensors="pt",
#         truncation=True,
#         max_length=1024
#     ).input_ids.to(device)

#     try:
#         outputs = sum_model.generate(
#             inputs,
#             max_length=max_length,
#             min_length=60,
#             num_beams=4,
#             length_penalty=2.0,
#             early_stopping=True
#         )

#         summary = sum_tokenizer.decode(
#             outputs[0],
#             skip_special_tokens=True
#         )

#         if len(summary.split()) < 20:
#             return "Ringkasan tidak tersedia."

#         return summary.strip()

#     except Exception:
#         return "Deskripsi tidak tersedia."