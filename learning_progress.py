
import streamlit as st
from datetime import datetime, timedelta, timezone


def load_progress(supabase, user_id):
    result = (
        supabase.table("learning_progress")
        .select("*")
        .eq("user_id", user_id)
        .execute()
    )

    if result.data:
        return result.data[0]

    progress = {
        "user_id": user_id,
        "xp": 0,
        "level": 1,
        "current_streak": 0,
        "longest_streak": 0,
        "last_activity_date": None,
        "completed_lessons": [],
        "quiz_scores": {},
        "achievements": []
    }

    supabase.table("learning_progress").insert(
        progress
    ).execute()

    return progress


def save_progress(supabase, progress):
    supabase.table("learning_progress").upsert(
        progress,
        on_conflict="user_id"
    ).execute()


def update_streak(progress):
    today = datetime.now(timezone.utc).date()
    yesterday = today - timedelta(days=1)

    last_activity = progress["last_activity_date"]

    if last_activity == str(today):
        return progress

    if last_activity == str(yesterday):
        progress["current_streak"] += 1
    else:
        progress["current_streak"] = 1

    progress["longest_streak"] = max(
        progress["current_streak"],
        progress["longest_streak"]
    )

    progress["last_activity_date"] = str(today)

    return progress


def add_xp(progress, amount):
    progress["xp"] += amount
    progress["level"] = progress["xp"] // 100 + 1

    return progress


def check_achievements(progress):
    achievements = progress["achievements"]

    milestones = {
        "First Lesson": len(
            progress["completed_lessons"]
        ) >= 1,

        "Dedicated Learner": len(
            progress["completed_lessons"]
        ) >= 5,

        "Knowledge Explorer": len(
            progress["completed_lessons"]
        ) >= 10,

        "Three Day Streak":
            progress["longest_streak"] >= 3,

        "One Week Streak":
            progress["longest_streak"] >= 7,

        "One Month Streak":
            progress["longest_streak"] >= 30,

        "Level 5":
            progress["level"] >= 5,

        "Level 10":
            progress["level"] >= 10
    }

    for achievement, unlocked in milestones.items():
        if unlocked and achievement not in achievements:
            achievements.append(achievement)

    return progress


def complete_lesson(supabase, progress, lesson):
    if lesson not in progress["completed_lessons"]:
        progress["completed_lessons"].append(lesson)
        progress = add_xp(progress, 20)

    progress = update_streak(progress)
    progress = check_achievements(progress)

    save_progress(supabase, progress)

    return progress


def complete_quiz(supabase, progress, quiz, score):
    previous_score = progress["quiz_scores"].get(quiz, 0)

    if score > previous_score:
        progress["quiz_scores"][quiz] = score

        progress = add_xp(
            progress,
            (score - previous_score) * 10
        )

    progress = update_streak(progress)
    progress = check_achievements(progress)

    save_progress(supabase, progress)

    return progress


def active_streak(progress):
    today = datetime.now(timezone.utc).date()
    yesterday = today - timedelta(days=1)

    if progress["last_activity_date"] in [
        str(today), str(yesterday)
    ]:
        return progress["current_streak"]

    return 0


def show_progress_sidebar(progress):
    st.sidebar.divider()
    st.sidebar.subheader("Your Learning Progress")

    st.sidebar.metric(
        "🔥 Daily Streak",
        f"{active_streak(progress)} days"
    )

    st.sidebar.metric(
        "⭐ Total XP",
        progress["xp"]
    )

    st.sidebar.metric(
        "🏆 Level",
        progress["level"]
    )

    xp_in_level = progress["xp"] % 100

    st.sidebar.progress(xp_in_level / 100)

    st.sidebar.caption(
        f"{100 - xp_in_level} XP until next level"
    )

    today = str(datetime.now(timezone.utc).date())

    if progress["last_activity_date"] != today:
        st.sidebar.warning(
            "Complete a lesson or quiz today "
            "to build or maintain your streak!"
        )
    else:
        st.sidebar.success(
            "Daily learning goal completed!"
        )


def show_progress_page(progress):
    st.title("🏆 My Learning Progress")
    st.caption("Track your investing education journey.")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Level", progress["level"])
    col2.metric("Total XP", progress["xp"])
    col3.metric("Daily Streak", active_streak(progress))
    col4.metric("Best Streak", progress["longest_streak"])

    st.subheader("Level Progress")

    xp_in_level = progress["xp"] % 100

    st.progress(xp_in_level / 100)
    st.write(f"{xp_in_level}/100 XP")

    st.divider()

    st.subheader("📚 Completed Lessons")

    st.metric(
        "Lessons Completed",
        len(progress["completed_lessons"])
    )

    for lesson in progress["completed_lessons"]:
        st.write(f"✅ {lesson}")

    st.divider()

    st.subheader("📝 Quiz Results")

    for quiz, score in progress["quiz_scores"].items():
        st.write(f"{quiz}: {score} correct")

    st.divider()

    st.subheader("🎖️ Achievements")

    if progress["achievements"]:
        for achievement in progress["achievements"]:
            st.success(f"🏅 {achievement}")
    else:
        st.info("Complete lessons to unlock achievements!")
