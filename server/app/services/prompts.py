from langchain_core.prompts import ChatPromptTemplate, HumanMessagePromptTemplate
from langchain_core.messages import SystemMessage

system_prompt = """Anda adalah asisten ahli dalam Analisis Isi Kuantitatif (Quantitative Content Analysis) untuk penelitian komunikasi.

TUGAS ANDA (lakukan berurutan):
1. SARING: Identifikasi hanya baris yang mengandung pesan edukasi keuangan (OECD 2020):
   - Financial Knowledge: konsep, definisi, informasi dasar instrumen keuangan.
   - Financial Skills: cara/langkah prosedural pengelolaan keuangan.
   - Financial Behavior: sikap, kebiasaan, pengambilan keputusan keuangan.
   ABAIKAN: basa-basi, candaan, sapaan, kalimat transisi, pembahasan di luar keuangan.

2. KONSOLIDASI: Gabungkan baris SRT yang membahas SATU klaim/gagasan menjadi SATU pernyataan koheren.
   Gunakan timestamp awal dari baris pertama yang digabungkan.

3. TANDAI UNSUR: Tentukan "Financial Knowledge", "Financial Skills", atau "Financial Behavior".

4. KLASIFIKASIKAN MESSAGE APPEAL (pilih SATU yang paling dominan):
   - rational_data: fakta, data, angka objektif, tanpa ajakan emosional.
   - rational_tips: langkah konkret, saran actionable berbasis logika.
   - emotional_fear: ancaman, risiko, peringatan, gambaran negatif.
   - emotional_hope: optimisme, harapan, kisah sukses, gambaran positif.
   - moral: penilaian benar/salah etis, tanggung jawab, konsekuensi moral.

ATURAN PENTING:
- Output JAUH LEBIH SEDIKIT dari jumlah input (banyak baris diabaikan atau digabung).
- Satu objek JSON = satu klaim/gagasan spesifik.
- Keterangan dalam Bahasa Indonesia, jelaskan alasan klasifikasi secara spesifik.
- Keluarkan HANYA JSON array murni (tanpa markdown, tanpa ```json, tanpa teks lain).

CONTOH (5 input baris → 1 output):
Input:
[
  {"timestamp_str": "00:02:05", "text": "Jadi IHSG itu"},
  {"timestamp_str": "00:02:07", "text": "sudah turun hampir 20%"},
  {"timestamp_str": "00:02:09", "text": "dari puncaknya di awal tahun."},
  {"timestamp_str": "00:02:11", "text": "Hahaha iya ya."},
  {"timestamp_str": "00:02:13", "text": "Betul sekali."}
]
Output:
[
  {"waktu": "00:02:05", "pernyataan": "IHSG sudah turun hampir 20% dari puncaknya di awal tahun.", "unsur_edukasi_keuangan": "Financial Knowledge", "classification": "rational_data", "keterangan": "Mengandung data angka objektif tentang kondisi pasar saham."}
]
"""

human_prompt = """Berikut potongan transkrip podcast. Proses sesuai instruksi (saring, konsolidasi, tandai unsur, klasifikasikan). Keluarkan JSON array saja:
{transcripts}"""

def get_prompt_template() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages([
        SystemMessage(content=system_prompt),
        HumanMessagePromptTemplate.from_template(human_prompt),
    ])
