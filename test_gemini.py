from app.core.ai import generate_ai_response

try:
    result = generate_ai_response(
        "Balas hanya dengan teks: Koneksi Gemini berhasil."
    )

    print("HASIL AI:")
    print(result)

except Exception as e:
    print("ERROR:")
    print(e)