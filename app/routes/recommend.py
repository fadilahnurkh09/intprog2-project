
from app.auth import get_current_user
from fastapi import Depends, APIRouter, HTTPException
from pydantic import BaseModel

from app.db import fetch_recommendations

router = APIRouter(prefix="/recommendations", tags=["Recommendations"], dependencies=[Depends(get_current_user)])

# Katalog 30 model kacamata. Nilai "style" HARUS sama dengan kunci GLASSES_FILES
# di app/routes/try_on.py dan nama file di assets/glasses/catalog30/<style>.png.
# Atur "suitable_for" sesuai aturan rekomendasi yang kamu inginkan.
GLASSES_CATALOG = [
    {
        "id": 1,
        "name": "Rectangular Frame",
        "style": "rectangular",
        "suitable_for": ["Oval", "Round", "Heart"],
        "description": "Bingkai bersudut untuk memberi kesan wajah lebih tegas.",
    },
    {
        "id": 2,
        "name": "Round Frame",
        "style": "round",
        "suitable_for": ["Square", "Oblong", "Oval"],
        "description": "Bingkai membulat untuk memberi kesan lebih lembut.",
    },
    {
        "id": 3,
        "name": "Cat-Eye Frame",
        "style": "cateye",
        "suitable_for": ["Round", "Square", "Heart"],
        "description": "Sudut bingkai terangkat untuk tampilan yang lebih tegas.",
    },
    {
        "id": 4,
        "name": "Aviator Frame",
        "style": "aviator",
        "suitable_for": ["Heart", "Oblong", "Oval"],
        "description": "Bingkai bergaya aviator dengan bentuk lensa khas.",
    },
    {
        "id": 5,
        "name": "Oval Frame",
        "style": "oval",
        "suitable_for": ["Square", "Oblong", "Heart"],
        "description": "Bingkai oval dengan garis yang lebih lembut.",
    },
    {
        "id": 6,
        "name": "Wayfarer Frame",
        "style": "wayfarer",
        "suitable_for": ["Oval", "Round", "Oblong"],
        "description": "Bingkai trapesium tebal yang klasik dan tegas.",
    },
    {
        "id": 7,
        "name": "Browline Frame",
        "style": "browline",
        "suitable_for": ["Oval", "Heart", "Round"],
        "description": "Bagian atas tebal menonjolkan alis, kesan rapi dan klasik.",
    },
    {
        "id": 8,
        "name": "Browline Round Frame",
        "style": "browline-round",
        "suitable_for": ["Oval", "Heart", "Square"],
        "description": "Perpaduan garis alis tebal dengan lensa membulat.",
    },
    {
        "id": 9,
        "name": "Butterfly Frame",
        "style": "butterfly",
        "suitable_for": ["Oval", "Square", "Heart"],
        "description": "Bingkai besar melebar ke samping dengan sentuhan dramatis.",
    },
    {
        "id": 10,
        "name": "Clubmaster Frame",
        "style": "clubmaster",
        "suitable_for": ["Oval", "Round", "Heart"],
        "description": "Gaya retro dengan bagian atas tebal dan bawah ramping.",
    },
    {
        "id": 11,
        "name": "D-Frame",
        "style": "d-frame",
        "suitable_for": ["Round", "Oval", "Oblong"],
        "description": "Lensa berbentuk huruf D dengan sisi atas lurus.",
    },
    {
        "id": 12,
        "name": "Double Bridge Frame",
        "style": "double-bridge",
        "suitable_for": ["Square", "Oval", "Oblong"],
        "description": "Dua jembatan hidung memberi kesan klasik ala aviator.",
    },
    {
        "id": 13,
        "name": "Flat Top Frame",
        "style": "flat-top",
        "suitable_for": ["Oval", "Round", "Heart"],
        "description": "Garis atas datar dengan bagian bawah melengkung.",
    },
    {
        "id": 14,
        "name": "Geometric Frame",
        "style": "geometric",
        "suitable_for": ["Oval", "Round", "Oblong"],
        "description": "Bentuk heksagonal bersudut untuk tampilan berani.",
    },
    {
        "id": 15,
        "name": "Hexagonal Frame",
        "style": "hexagonal",
        "suitable_for": ["Oval", "Round", "Oblong"],
        "description": "Lensa enam sisi yang modern dan berkarakter.",
    },
    {
        "id": 16,
        "name": "Keyhole Bridge Frame",
        "style": "keyhole-bridge",
        "suitable_for": ["Round", "Oval", "Heart"],
        "description": "Jembatan hidung berbentuk lubang kunci bergaya vintage.",
    },
    {
        "id": 17,
        "name": "Narrow Frame",
        "style": "narrow",
        "suitable_for": ["Round", "Square", "Heart"],
        "description": "Bingkai ramping dan sempit untuk kesan minimalis.",
    },
    {
        "id": 18,
        "name": "Octagonal Frame",
        "style": "octagonal",
        "suitable_for": ["Round", "Oval", "Oblong"],
        "description": "Lensa delapan sisi yang unik namun tetap rapi.",
    },
    {
        "id": 19,
        "name": "Oversized Frame",
        "style": "oversized",
        "suitable_for": ["Oval", "Oblong", "Heart"],
        "description": "Bingkai besar yang menonjol dan menutup area mata lebar.",
    },
    {
        "id": 20,
        "name": "Panto Frame",
        "style": "panto",
        "suitable_for": ["Square", "Heart", "Oblong"],
        "description": "Bentuk bulat dengan bagian atas sedikit rata.",
    },
    {
        "id": 21,
        "name": "Rimless Frame",
        "style": "rimless",
        "suitable_for": ["Oval", "Square", "Heart"],
        "description": "Tanpa rangka sehingga tampil ringan dan tidak mencolok.",
    },
    {
        "id": 22,
        "name": "Semi-Rimless Frame",
        "style": "semi-rimless",
        "suitable_for": ["Oval", "Heart", "Oblong"],
        "description": "Rangka hanya di bagian atas, ringan dan profesional.",
    },
    {
        "id": 23,
        "name": "Shield Frame",
        "style": "shield",
        "suitable_for": ["Oblong", "Oval", "Square"],
        "description": "Satu lensa lebar yang menutup kedua mata, gaya sporty.",
    },
    {
        "id": 24,
        "name": "Sport Frame",
        "style": "sport",
        "suitable_for": ["Oval", "Square", "Round"],
        "description": "Bingkai ringan dan kokoh untuk aktivitas luar ruangan.",
    },
    {
        "id": 25,
        "name": "Square Frame",
        "style": "square",
        "suitable_for": ["Round", "Oval", "Oblong"],
        "description": "Bingkai kotak yang memberi struktur pada wajah lembut.",
    },
    {
        "id": 26,
        "name": "Transparent Frame",
        "style": "transparent",
        "suitable_for": ["Oval", "Heart", "Round"],
        "description": "Rangka bening yang tampil ringan dan modern.",
    },
    {
        "id": 27,
        "name": "Upswept Frame",
        "style": "upswept",
        "suitable_for": ["Round", "Square", "Heart"],
        "description": "Sudut luar terangkat untuk efek mengangkat wajah.",
    },
    {
        "id": 28,
        "name": "Vintage Frame",
        "style": "vintage",
        "suitable_for": ["Oval", "Heart", "Square"],
        "description": "Gaya klasik retro yang berkarakter.",
    },
    {
        "id": 29,
        "name": "Wire Frame",
        "style": "wire",
        "suitable_for": ["Square", "Round", "Oval"],
        "description": "Rangka kawat tipis yang ringan dan elegan.",
    },
    {
        "id": 30,
        "name": "Wraparound Frame",
        "style": "wraparound",
        "suitable_for": ["Oval", "Square", "Oblong"],
        "description": "Bingkai melengkung mengikuti kontur wajah.",
    },
]


# Jumlah maksimal rekomendasi per bentuk wajah (urutan = urutan di GLASSES_CATALOG).
# Ubah angkanya, atau isi None untuk menampilkan SEMUA model yang cocok.
MAX_RECOMMENDATIONS = 5  # User Manual: 3-5 rekomendasi per bentuk wajah


def recommend_for(face_shape: str):
    # Utama: baca dari PostgreSQL. Cadangan: katalog di memori (di bawah).
    from_db = fetch_recommendations(face_shape, MAX_RECOMMENDATIONS or None)
    if from_db is not None:
        return from_db

    matches = [
        {
            "id": item["id"],
            "name": item["name"],
            "style": item["style"],
            "description": item["description"],
        }
        for item in GLASSES_CATALOG
        if face_shape in item["suitable_for"]
    ]
    return matches[:MAX_RECOMMENDATIONS] if MAX_RECOMMENDATIONS else matches


class RecommendationRequest(BaseModel):
    face_shape: str


@router.post("")
def get_recommendations(request: RecommendationRequest):
    face_shape = request.face_shape.strip().title()

    valid_shapes = {"Heart", "Oblong", "Oval", "Round", "Square"}

    if face_shape not in valid_shapes:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Bentuk wajah tidak valid.",
                "valid_face_shapes": sorted(valid_shapes),
            },
        )

    recommendations = recommend_for(face_shape)

    return {
        "success": True,
        "face_shape": face_shape,
        "recommendations": recommendations,
    }
