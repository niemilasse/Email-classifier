
import database
import fetch_emails

from classifier import classify_email
from AI_review import AI_review


CONFIDENCE_THRESHOLD = 0.6

database.create_tables()
database.ensure_ai_columns()

messages = fetch_emails.fetch_emails(limit=20)

stats = {
    "fetched": len(messages),
    "new": 0,
    "classified": 0,
    "ollama_analysed": 0,
    "needs_action": 0,
    "reply_suggestions": 0,
    "failed": 0,
    "Work": 0,
    "School": 0,
    "Finance": 0,
    "Personal": 0,
    "Newsletter": 0,
    "Shopping": 0,
    "Other": 0
}

reply_suggestions = []

for msg in messages:

    is_new = database.save_email(
        email_uid=msg["uid"],
        sender=msg["sender"],
        title=msg["title"],
        body=msg["body"]
    )

    if not is_new:
        continue
    stats["new"] += 1

    ml_result = classify_email(
        msg["title"],
        msg["body"]
    )

    ml_category = ml_result["category"]
    confidence = ml_result["confidence"]

    final_category = ml_category
    stats["classified"] += 1

    print("\n----------------------")
    print("Title:", msg["title"])
    print("ML category:", ml_category)
    print("ML confidence:", confidence)

    is_uncertain = confidence < CONFIDENCE_THRESHOLD
    is_likely_newsletter = ml_category == "Newsletter"

    should_run_ollama = is_uncertain or not is_likely_newsletter

    if should_run_ollama:

        print("\nOllama is analysing the email...")

        try:
            ai_result = AI_review(
                msg["title"],
                msg["body"],
                ml_category,
                confidence
            )

            if is_uncertain:
                final_category = ai_result["category"]

            if final_category == "Newsletter":
                ai_result["needs_action"] = False
                ai_result["reply_needed"] = False
                ai_result["reply_suggestion"] = ""

            database.update_ai_analysis(
                email_uid=msg["uid"],
                ml_category=ml_category,
                final_category=final_category,
                needs_action=ai_result["needs_action"],
                action_reason=ai_result["action_reason"],
                priority=ai_result["priority"],
                reply_needed=ai_result["reply_needed"],
                reply_suggestion=ai_result["reply_suggestion"]
            )

            print("Final category:", final_category)
            print("Needs action:", ai_result["needs_action"])
            print("Priority:", ai_result["priority"])
            print("Reason:", ai_result["action_reason"])

            if ai_result["reply_needed"]:
                print("\nSuggested reply:")
                print(ai_result["reply_suggestion"])

            stats["ollama_analysed"] +=1
            if ai_result["needs_action"]:
                stats["needs_action"] += 1
            if ai_result["reply_suggestion"] != "":
                stats["reply_suggestions"] += 1
                reply_suggestions += ai_result["reply_suggestion"]
            stats[final_category] += 1

        except Exception as error:

            print("Ollama analysis failed:", error)

            database.update_ai_analysis(
                email_uid=msg["uid"],
                ml_category=ml_category,
                final_category=final_category,
                needs_action=None,
                action_reason="Ollama analysis failed",
                priority=None,
                reply_needed=None,
                reply_suggestion=None
            )

            stats["failed"] += 1

    else:

        database.update_ai_analysis(
            email_uid=msg["uid"],
            ml_category=ml_category,
            final_category=final_category,
            needs_action=False,
            action_reason="Newsletter excluded from action analysis or training",
            priority=None,
            reply_needed=False,
            reply_suggestion=""
        )

        print("Newsletter detected. Ollama skipped.")



    print("\n" + "=" * 45)
    print("          EMAIL SESSION SUMMARY")
    print("=" * 45)

    print(f"Emails fetched:          {stats['fetched']}")
    print(f"New emails saved:        {stats['new']}")
    print(f"Emails classified:       {stats['classified']}")
    print(f"Ollama analyses:         {stats['ollama_analysed']}")
    print(f"Emails needing action:   {stats['needs_action']}")
    print(f"Reply suggestions:       {stats['reply_suggestions']}")
    print(f"Failed emails:           {stats['failed']}")

    print("\nCATEGORY BREAKDOWN")
    print(f"Work:                    {stats['Work']}")
    print(f"School:                  {stats['School']}")
    print(f"Finance:                 {stats['Finance']}")
    print(f"Personal:                {stats['Personal']}")
    print(f"Newsletter:              {stats['Newsletter']}")
    print(f"Shopping:                {stats['Shopping']}")
    print(f"Other:                   {stats['Other']}")

    print("\nREPLY SUGGESTIONS")
    if len(reply_suggestions) == 0:
        print("No reply suggestions.")
    for reply in reply_suggestions:
        print("\n", reply)

    """
    print("\n----------------------")
    print("Final category:", final_category)

    correct = input(
        "Is this category correct? (y/n): "
    ).lower().strip()

    if correct == "n":

        print("\nAvailable categories:")

        categories = [
            "Work",
            "School",
            "Finance",
            "Personal",
            "Newsletter",
            "Shopping",
            "Other"
        ]

        for i, category in enumerate(categories, 1):
            print(f"{i}. {category}")

        choice = input("Enter category number: ")

        if choice.isdigit() and 1 <= int(choice) <= len(categories):

            corrected = categories[int(choice) - 1]

            database.save_feedback(
                email_uid=msg["uid"],
                predicted_category=final_category,
                corrected_category=corrected
            )

            print("Correction saved!")

        else:
            print("Invalid category. No correction saved.")

    else:
        print("Prediction accepted!")"""


    print("Processing complete.")
