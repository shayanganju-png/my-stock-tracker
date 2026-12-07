
import streamlit as st
import learning_academy as la
import learning_progress as lp


# Display all learning modules
def show_academy(supabase, progress, quiz_only=False):

    modules = list(la.ACADEMY.keys())

    if "academy_module" not in st.session_state:
        st.session_state.academy_module = None

    if st.session_state.academy_module is None:

        if quiz_only:
            st.title("🏆 Knowledge Challenges")
            st.caption("Master the market, one level at a time.")
        else:
            st.title("📚 QuanTora Learning Academy")
            st.caption("Your journey towards financial knowledge.")

        completed = progress["completed_lessons"]
        scores = progress["quiz_scores"]

        total_lessons = sum(
            len(module["lessons"])
            for module in la.ACADEMY.values()
        )

        completed_count = sum(
            f"{name}::{lesson}" in completed
            for name, module in la.ACADEMY.items()
            for lesson in module["lessons"]
        )

        st.progress(completed_count / total_lessons)
        st.caption(
            f"{completed_count}/{total_lessons} lessons completed"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("⭐ XP", progress["xp"])
        col2.metric("🏆 Level", progress["level"])
        col3.metric("🔥 Streak", lp.active_streak(progress))

        st.divider()

        for i, name in enumerate(modules):

            module = la.ACADEMY[name]
            questions = module["quiz"]

            best = scores.get(name, 0)

            unlocked = (
                i == 0 or
                scores.get(modules[i - 1], 0) >= 4
            )

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:

                    if best >= 4:
                        st.subheader(f"✅ {name}")
                    elif unlocked:
                        st.subheader(f"🚀 {name}")
                    else:
                        st.subheader(f"🔒 {name}")

                    st.caption(
                        f"3 lessons | {len(questions)} questions"
                    )

                    st.write(
                        f"Personal best: {best}/{len(questions)}"
                    )

                    st.progress(best / len(questions))

                with col2:

                    if unlocked:

                        if st.button(
                            "Start Quiz" if quiz_only else "Start Learning",
                            key=f"module_{i}",
                            use_container_width=True
                        ):

                            open_module(name, quiz_only)
                            st.rerun()

                    else:
                        st.caption("Pass previous quiz to unlock")

    else:

        name = st.session_state.academy_module

        if st.button("← Back to Learning Path"):
            st.session_state.academy_module = None
            st.rerun()

        if st.session_state.academy_mode == "lesson":
            show_lesson(supabase, progress, name)

        elif st.session_state.academy_mode == "quiz":
            show_quiz(supabase, progress, name)

        elif st.session_state.academy_mode == "results":
            show_results(progress, name)


# Open a module and reset its activity
def open_module(name, quiz_only=False):

    st.session_state.academy_module = name

    st.session_state.academy_mode = (
        "quiz" if quiz_only else "lesson"
    )

    st.session_state.lesson_index = 0
    st.session_state.question_index = 0
    st.session_state.academy_score = 0
    st.session_state.answer_checked = False
    st.session_state.selected_answer = None
    st.session_state.academy_earned_xp = 0


# Display one lesson at a time
def show_lesson(supabase, progress, name):

    lessons = list(la.ACADEMY[name]["lessons"].items())

    index = st.session_state.lesson_index

    title, content = lessons[index]

    st.title(name)

    st.progress((index + 1) / len(lessons))

    st.caption(
        f"Lesson {index + 1} of {len(lessons)}"
    )

    with st.container(border=True):

        st.header(f"📖 {title}")
        st.write(content)

        lesson_id = f"{name}::{title}"

        if lesson_id in progress["completed_lessons"]:
            st.success("Lesson already completed!")
        else:
            st.info("⭐ Complete this lesson to earn 20 XP.")

    col1, col2 = st.columns(2)

    with col1:

        if index > 0:

            if st.button("← Previous Lesson"):
                st.session_state.lesson_index -= 1
                st.rerun()

    with col2:

        button_text = (
            "Complete & Next Lesson →"
            if index < len(lessons) - 1
            else "Complete & Start Quiz →"
        )

        if st.button(
            button_text,
            type="primary",
            use_container_width=True
        ):

            lp.complete_lesson(
                supabase,
                progress,
                lesson_id
            )

            if index < len(lessons) - 1:
                st.session_state.lesson_index += 1
            else:
                st.session_state.academy_mode = "quiz"

            st.rerun()


# Display one quiz question at a time
def show_quiz(supabase, progress, name):

    questions = la.ACADEMY[name]["quiz"]

    index = st.session_state.question_index

    question, options, correct, explanation = questions[index]

    st.title(f"🏆 {name}")

    col1, col2 = st.columns(2)

    col1.metric(
        "Question",
        f"{index + 1}/{len(questions)}"
    )

    col2.metric(
        "Correct Answers",
        st.session_state.academy_score
    )

    st.progress(index / len(questions))

    st.divider()

    st.subheader(question)

    checked = st.session_state.answer_checked

    for i, option in enumerate(options):

        selected = st.session_state.selected_answer == i

        label = f"{chr(65 + i)}. {option}"

        if checked and i == correct:
            label = f"✅ {label}"

        elif checked and selected:
            label = f"❌ {label}"

        elif selected:
            label = f"🔘 {label}"

        if st.button(
            label,
            key=f"answer_{index}_{i}",
            use_container_width=True,
            disabled=checked,
            type="primary" if selected else "secondary"
        ):

            st.session_state.selected_answer = i
            st.rerun()

    if not checked:

        if st.button(
            "Check Answer",
            type="primary",
            use_container_width=True,
            disabled=(
                st.session_state.selected_answer is None
            )
        ):

            st.session_state.answer_checked = True

            if st.session_state.selected_answer == correct:
                st.session_state.academy_score += 1

            st.rerun()

    else:

        if st.session_state.selected_answer == correct:
            st.success("🎉 Correct! Excellent work.")
        else:
            st.error("Not quite! Keep learning.")

        st.info(explanation)

        final_question = index == len(questions) - 1

        if st.button(
            "Finish Quiz" if final_question else "Next Question →",
            type="primary",
            use_container_width=True
        ):

            if final_question:

                old_xp = progress["xp"]

                lp.complete_quiz(
                    supabase,
                    progress,
                    name,
                    st.session_state.academy_score
                )

                st.session_state.academy_earned_xp = (
                    progress["xp"] - old_xp
                )

                st.session_state.academy_mode = "results"
                st.session_state.academy_celebrate = True

            else:

                st.session_state.question_index += 1
                st.session_state.answer_checked = False
                st.session_state.selected_answer = None

            st.rerun()


# Display quiz results and unlock the next module
def show_results(progress, name):

    modules = list(la.ACADEMY.keys())

    score = st.session_state.academy_score
    total = len(la.ACADEMY[name]["quiz"])

    percentage = score / total * 100

    st.title("🎉 Challenge Complete!")

    if st.session_state.pop("academy_celebrate", False):

        if score == total:
            st.balloons()

    col1, col2, col3 = st.columns(3)

    col1.metric("Score", f"{score}/{total}")

    col2.metric("Accuracy", f"{percentage:.0f}%")

    col3.metric(
        "XP Earned",
        st.session_state.academy_earned_xp
    )

    st.progress(score / total)

    if score == total:
        st.success("⭐⭐⭐ Perfect Score!")

    elif percentage >= 80:
        st.success("⭐⭐ Great Work!")

    else:
        st.warning("⭐ Keep Practising!")

    st.divider()

    if percentage >= 80:

        index = modules.index(name)

        if index < len(modules) - 1:

            st.success("🔓 Next module unlocked!")

            col1, col2 = st.columns(2)

            with col1:
                if st.button("Next Module →"):
                    open_module(modules[index + 1])
                    st.rerun()

            with col2:
                if st.button("Next Quiz →"):
                    open_module(modules[index + 1], True)
                    st.rerun()

        else:
            st.success("🏆 You passed the final challenge!")

    else:
        st.info("Score at least 80% to unlock the next module.")

    if st.button("Try Again"):
        open_module(name, True)
        st.rerun()

    if st.button("Return to Learning Path"):
        st.session_state.academy_module = None
        st.rerun()

