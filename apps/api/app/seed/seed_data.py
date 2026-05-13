from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.security import hash_password
from app.core.enums import (
    CourseDifficulty,
    CourseStatus,
    PostContentType,
    QuestionStatus,
    QuestionUrgency,
    TrailMemberRole,
    TrailType,
    TrustLabel,
    UserRole,
    VerificationStatus,
)
from app.db.session import SessionLocal
from app.models import (
    AgronomistVerification,
    Answer,
    Course,
    Crop,
    Lesson,
    Post,
    Profile,
    Question,
    Trail,
    TrailMember,
    User,
)

ADMIN_EMAIL = "admin@elephanttrails.local"


def _user(
    db: Session,
    email: str,
    password: str,
    name: str,
    role: UserRole,
    *,
    language: str = "en",
) -> User:
    user = User(
        email=email,
        password_hash=hash_password(password),
        name=name,
        role=role.value,
        preferred_language=language,
        is_active=True,
    )
    db.add(user)
    db.flush()
    return user


def _profile(
    db: Session,
    user: User,
    *,
    bio: str,
    district: str,
    city: str,
    expertise: list[str] | None = None,
    crops: list[str] | None = None,
) -> Profile:
    profile = Profile(
        user_id=user.id,
        bio=bio,
        district=district,
        city=city,
        expertise_tags=expertise or [],
        crops_interested=crops or [],
    )
    db.add(profile)
    return profile


def seed() -> None:
    db: Session = SessionLocal()
    try:
        existing = db.execute(
            select(User).where(User.email == ADMIN_EMAIL)
        ).scalar_one_or_none()
        if existing is not None:
            print(f"Seed already applied (found {ADMIN_EMAIL}). Skipping.")
            return

        # --- Users -----------------------------------------------------------
        admin = _user(db, ADMIN_EMAIL, "admin123", "Admin User", UserRole.ADMIN)
        agronomist = _user(
            db,
            "agronomist@elephanttrails.local",
            "demo123",
            "Dr. Meena Selvam",
            UserRole.AGRONOMIST,
            language="ta",
        )
        student = _user(
            db,
            "student@elephanttrails.local",
            "demo123",
            "Karthik R",
            UserRole.STUDENT,
        )
        farmer = _user(
            db,
            "farmer@elephanttrails.local",
            "demo123",
            "Murugan Pandian",
            UserRole.FARMER,
            language="ta",
        )

        # --- Profiles --------------------------------------------------------
        _profile(
            db,
            admin,
            bio="Platform administrator.",
            district="Chennai",
            city="Chennai",
        )
        _profile(
            db,
            agronomist,
            bio="20+ years in sustainable paddy and millet agronomy across Tamil Nadu.",
            district="Thanjavur",
            city="Thanjavur",
            expertise=["paddy", "millets", "soil_health", "water_management"],
            crops=["Paddy", "Millets"],
        )
        _profile(
            db,
            student,
            bio="MSc Agronomy student at TNAU, Coimbatore.",
            district="Coimbatore",
            city="Coimbatore",
            crops=["Cotton", "Millets"],
        )
        _profile(
            db,
            farmer,
            bio="Smallholder paddy farmer in the Cauvery delta.",
            district="Thanjavur",
            city="Kumbakonam",
            crops=["Paddy", "Coconut"],
        )

        # --- Agronomist verification (pre-approved) --------------------------
        verification = AgronomistVerification(
            user_id=agronomist.id,
            qualification_title="PhD, Agronomy",
            institution="Tamil Nadu Agricultural University",
            years_of_experience=22,
            document_url="https://example.invalid/credentials/meena-selvam.pdf",
            status=VerificationStatus.APPROVED.value,
            review_notes="Pre-approved for demo seed.",
            reviewed_by=admin.id,
            reviewed_at=datetime.now(timezone.utc),
        )
        db.add(verification)

        # --- Crops -----------------------------------------------------------
        crop_specs = [
            ("Paddy", "நெல்", "cereal"),
            ("Millets", "சிறுதானியம்", "cereal"),
            ("Banana", "வாழை", "fruit"),
            ("Sugarcane", "கரும்பு", "cash_crop"),
            ("Cotton", "பருத்தி", "cash_crop"),
            ("Groundnut", "நிலக்கடலை", "oilseed"),
            ("Coconut", "தென்னை", "plantation"),
            ("Vegetables", "காய்கறிகள்", "vegetable"),
            ("Flowers", "பூக்கள்", "horticulture"),
            ("Terrace Gardening", "மொட்டை மாடி தோட்டம்", "urban"),
            ("Native Plants", "உள்ளூர் தாவரங்கள்", "biodiversity"),
        ]
        crops: dict[str, Crop] = {}
        for name_en, name_ta, category in crop_specs:
            crop = Crop(name_en=name_en, name_ta=name_ta, category=category)
            db.add(crop)
            crops[name_en] = crop
        db.flush()

        # --- Trails ----------------------------------------------------------
        trail_specs = [
            (
                "Thanjavur Paddy Trail",
                "தஞ்சாவூர் நெல் தாரை",
                "Paddy growers, agronomists, and researchers in the Cauvery delta.",
                TrailType.DISTRICT_CROP,
                "Thanjavur",
                "Paddy",
            ),
            (
                "Tamil Nadu Soil Health Trail",
                "தமிழ்நாடு மண் வளம் தாரை",
                "Soil testing, organic amendments, and long-term fertility for TN soils.",
                TrailType.SUSTAINABILITY,
                None,
                None,
            ),
            (
                "Coimbatore Organic Farming Trail",
                "கோயம்புத்தூர் இயற்கை விவசாய தாரை",
                "Certified-organic and natural farming practices around Kongu Nadu.",
                TrailType.DISTRICT_CROP,
                "Coimbatore",
                None,
            ),
            (
                "Madurai Millets Trail",
                "மதுரை சிறுதானிய தாரை",
                "Reviving native millet varieties in dryland southern Tamil Nadu.",
                TrailType.DISTRICT_CROP,
                "Madurai",
                "Millets",
            ),
            (
                "Chennai Terrace Gardening Trail",
                "சென்னை மொட்டை மாடி தோட்ட தாரை",
                "Urban food, composting, and pollinator-friendly balconies in Chennai.",
                TrailType.TERRACE_GARDENING,
                "Chennai",
                "Terrace Gardening",
            ),
            (
                "Water Conservation Trail",
                "நீர் சேமிப்பு தாரை",
                "Drip, AWD paddy, farm ponds, and watershed practices.",
                TrailType.SUSTAINABILITY,
                None,
                None,
            ),
            (
                "Native Crops Trail",
                "உள்ளூர் பயிர் தாரை",
                "Heirloom and native crop varieties suited to TN agro-climates.",
                TrailType.CROP,
                None,
                "Native Plants",
            ),
        ]
        trails: dict[str, Trail] = {}
        for name_en, name_ta, desc, ttype, district, crop_name in trail_specs:
            trail = Trail(
                name_en=name_en,
                name_ta=name_ta,
                description=desc,
                trail_type=ttype.value,
                district=district,
                crop_id=crops[crop_name].id if crop_name else None,
                created_by=admin.id,
            )
            db.add(trail)
            trails[name_en] = trail
        db.flush()

        # --- Trail memberships ----------------------------------------------
        for trail_name, member, role in [
            ("Thanjavur Paddy Trail", agronomist, TrailMemberRole.OWNER),
            ("Thanjavur Paddy Trail", farmer, TrailMemberRole.MEMBER),
            ("Tamil Nadu Soil Health Trail", agronomist, TrailMemberRole.MODERATOR),
            ("Madurai Millets Trail", agronomist, TrailMemberRole.MEMBER),
            ("Madurai Millets Trail", student, TrailMemberRole.MEMBER),
            ("Coimbatore Organic Farming Trail", student, TrailMemberRole.MEMBER),
            ("Chennai Terrace Gardening Trail", student, TrailMemberRole.MEMBER),
        ]:
            db.add(
                TrailMember(
                    trail_id=trails[trail_name].id,
                    user_id=member.id,
                    member_role=role.value,
                )
            )

        # --- Posts (5) -------------------------------------------------------
        posts_data = [
            {
                "author": agronomist,
                "trail": "Thanjavur Paddy Trail",
                "title": "Alternate wetting and drying for delta paddy",
                "content": (
                    "AWD irrigation can cut water use 20-30% in Thanjavur paddy "
                    "without yield loss when soil percolation is moderate. "
                    "Track water with a simple PVC field tube."
                ),
                "crop": "Paddy",
                "district": "Thanjavur",
                "content_type": PostContentType.INSIGHT,
                "trust": TrustLabel.EXPERT_INSIGHT,
            },
            {
                "author": agronomist,
                "trail": "Madurai Millets Trail",
                "title": "Why kambu still beats hybrid maize on Madurai dryland",
                "content": (
                    "Pearl millet yields more reliably than hybrid maize on "
                    "rainfed black soils with <500mm. Costs are also a third."
                ),
                "crop": "Millets",
                "district": "Madurai",
                "content_type": PostContentType.INSIGHT,
                "trust": TrustLabel.RESEARCH_BACKED,
            },
            {
                "author": student,
                "trail": "Coimbatore Organic Farming Trail",
                "title": "Field note: cover-crop trial at TNAU farm",
                "content": (
                    "Sunhemp + cowpea cover before cotton showed visible "
                    "biomass gains by week 6. Recording soil-temp and moisture daily."
                ),
                "crop": "Cotton",
                "district": "Coimbatore",
                "content_type": PostContentType.FIELD_NOTE,
                "trust": TrustLabel.COMMUNITY_EXPERIENCE,
            },
            {
                "author": agronomist,
                "trail": "Chennai Terrace Gardening Trail",
                "title": "A simple 3-bin compost system for Chennai apartments",
                "content": (
                    "Use three plastic crates, drilled. Layer wet kitchen scraps "
                    "with dry leaves. Rotate weekly. No smell if ratio is right."
                ),
                "crop": "Terrace Gardening",
                "district": "Chennai",
                "content_type": PostContentType.SUSTAINABILITY_IDEA,
                "trust": TrustLabel.EXPERT_INSIGHT,
            },
            {
                "author": farmer,
                "trail": "Native Crops Trail",
                "title": "Native seed exchange this Saturday in Kumbakonam",
                "content": (
                    "Bringing kuruvai paddy, kambu, and varagu seed for free "
                    "exchange at the Kumbakonam grama sabha. 9am-noon."
                ),
                "crop": None,
                "district": "Thanjavur",
                "content_type": PostContentType.EVENT,
                "trust": TrustLabel.COMMUNITY_EXPERIENCE,
            },
        ]
        for p in posts_data:
            db.add(
                Post(
                    author_id=p["author"].id,
                    trail_id=trails[p["trail"]].id if p["trail"] else None,
                    title=p["title"],
                    content=p["content"],
                    crop_id=crops[p["crop"]].id if p["crop"] else None,
                    district=p["district"],
                    content_type=p["content_type"].value,
                    trust_label=p["trust"].value,
                )
            )

        # --- Questions (5) ---------------------------------------------------
        questions_data = [
            {
                "author": farmer,
                "title": "Brown plant hopper damage on samba paddy in Thanjavur",
                "description": (
                    "Patches of hopper burn appearing on my 45-day samba paddy. "
                    "What's the safest control without heavy chemicals?"
                ),
                "crop": "Paddy",
                "district": "Thanjavur",
                "trail": "Thanjavur Paddy Trail",
                "urgency": QuestionUrgency.HIGH,
            },
            {
                "author": student,
                "title": "Pearl millet vs barnyard millet for Madurai rainfed plots",
                "description": (
                    "Planning a trial on a 1-acre dryland plot near Melur. "
                    "Which crop suits a 380mm season better?"
                ),
                "crop": "Millets",
                "district": "Madurai",
                "trail": "Madurai Millets Trail",
                "urgency": QuestionUrgency.NORMAL,
            },
            {
                "author": farmer,
                "title": "Coconut leaf yellowing — root wilt or potash deficiency?",
                "description": (
                    "Lower fronds yellowing on 8-year coconut palms in Pollachi. "
                    "Soil test pending. What should I look at first?"
                ),
                "crop": "Coconut",
                "district": "Coimbatore",
                "trail": None,
                "urgency": QuestionUrgency.NORMAL,
            },
            {
                "author": student,
                "title": "Terrace compost smelling sour — what's the fix?",
                "description": (
                    "Two weeks in and the bin smells sour, lots of fruit flies. "
                    "Adding more dry leaves help, or do I need to restart?"
                ),
                "crop": "Terrace Gardening",
                "district": "Chennai",
                "trail": "Chennai Terrace Gardening Trail",
                "urgency": QuestionUrgency.LOW,
            },
            {
                "author": farmer,
                "title": "Drought-tolerant cotton varieties for western Tamil Nadu",
                "description": (
                    "Looking for non-Bt cotton varieties that handle 2-3 dry "
                    "weeks in flowering. Any seeds available locally?"
                ),
                "crop": "Cotton",
                "district": "Coimbatore",
                "trail": "Coimbatore Organic Farming Trail",
                "urgency": QuestionUrgency.NORMAL,
            },
        ]
        questions: list[Question] = []
        for q in questions_data:
            question = Question(
                author_id=q["author"].id,
                title=q["title"],
                description=q["description"],
                crop_id=crops[q["crop"]].id if q["crop"] else None,
                district=q["district"],
                trail_id=trails[q["trail"]].id if q["trail"] else None,
                urgency=q["urgency"].value,
                status=QuestionStatus.OPEN.value,
            )
            db.add(question)
            questions.append(question)
        db.flush()

        # --- Answers (5) -----------------------------------------------------
        answers_data = [
            (
                questions[0],
                agronomist,
                "BPH responds well to neem oil 2% spray + draining the field for "
                "3-4 days to disrupt nymph hatching. Avoid pyrethroid sprays — "
                "they wipe out predators and trigger resurgence.",
                True,
                True,
            ),
            (
                questions[1],
                agronomist,
                "Pearl millet (kambu) handles 380mm rainfall reliably; barnyard "
                "(kuthiravali) prefers slightly more. For Melur, kambu is the "
                "safer bet — pick a short-duration variety like CO 9.",
                True,
                False,
            ),
            (
                questions[2],
                agronomist,
                "Yellowing in lower fronds with 'flaccid leaflets' look = root "
                "(wilt) disease. If leaves are upright but pale, suspect K "
                "deficiency. Don't apply fertilizer until you rule out wilt.",
                True,
                True,
            ),
            (
                questions[3],
                student,
                "Sour smell = anaerobic. Add dry leaves and turn the pile every "
                "2-3 days. Cover with newspaper to deter fruit flies. Don't restart.",
                False,
                False,
            ),
            (
                questions[4],
                agronomist,
                "Try Suraj or LRA 5166 — both reasonably drought-tolerant non-Bt "
                "varieties. Tamil Nadu State Seed Corporation outlets in Coimbatore "
                "usually stock them in May-June.",
                True,
                False,
            ),
        ]
        for question, author, content, is_expert, is_verified in answers_data:
            answer = Answer(
                question_id=question.id,
                author_id=author.id,
                content=content,
                is_expert_answer=is_expert,
                is_verified=is_verified,
                verified_by=admin.id if is_verified else None,
                verified_at=datetime.now(timezone.utc) if is_verified else None,
            )
            db.add(answer)
            if is_verified:
                question.status = QuestionStatus.VERIFIED.value
            elif is_expert or not is_expert:
                question.status = QuestionStatus.ANSWERED.value

        # --- Courses + lessons ----------------------------------------------
        course_paddy = Course(
            title_en="Sustainable Paddy Farming in Tamil Nadu",
            title_ta="தமிழ்நாட்டில் நிலையான நெல் சாகுபடி",
            description=(
                "AWD irrigation, integrated nutrient management, and pest "
                "scouting for delta and dryland paddy systems."
            ),
            created_by=agronomist.id,
            difficulty=CourseDifficulty.BEGINNER.value,
            language="en",
            status=CourseStatus.PUBLISHED.value,
        )
        course_terrace = Course(
            title_en="Terrace Gardening Basics",
            title_ta="மொட்டை மாடி தோட்டம் — அடிப்படை",
            description=(
                "Containers, soil mix, composting, and seasonal vegetable planning "
                "for Chennai and Coimbatore terraces."
            ),
            created_by=agronomist.id,
            difficulty=CourseDifficulty.BEGINNER.value,
            language="en",
            status=CourseStatus.PUBLISHED.value,
        )
        db.add_all([course_paddy, course_terrace])
        db.flush()

        lessons_data = [
            (
                course_paddy,
                "Why sustainable paddy?",
                "ஏன் நிலையான நெல் சாகுபடி?",
                "Why TN's water and soil need a shift away from continuous flooding.",
                None,
                1,
            ),
            (
                course_paddy,
                "AWD irrigation in practice",
                "AWD நீர்ப்பாசனம் — செயல்முறை",
                "Field tube method, when to re-flood, common mistakes.",
                None,
                2,
            ),
            (
                course_terrace,
                "Choosing containers and soil mix",
                "பாத்திரங்கள் மற்றும் மண் கலவை",
                "Grow bags vs pots, ideal cocopeat-compost ratios for Chennai sun.",
                None,
                1,
            ),
            (
                course_terrace,
                "Composting kitchen waste",
                "சமையலறை கழிவுகளை உரமாக்குதல்",
                "Brown:green ratio, three-bin rotation, troubleshooting smell.",
                None,
                2,
            ),
        ]
        for course, te, tt, ce, ct, idx in lessons_data:
            db.add(
                Lesson(
                    course_id=course.id,
                    title_en=te,
                    title_ta=tt,
                    content_en=ce,
                    content_ta=ct,
                    order_index=idx,
                )
            )

        db.commit()
        print("Seed complete.")
        print("  Users:    admin, agronomist (verified), student, farmer")
        print(f"  Crops:    {len(crops)}")
        print(f"  Trails:   {len(trails)}")
        print(f"  Posts:    {len(posts_data)}")
        print(f"  Q & A:    {len(questions_data)} questions, {len(answers_data)} answers")
        print(f"  Courses:  2 (with {len(lessons_data)} lessons)")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
