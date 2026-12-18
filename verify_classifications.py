
import database

CATEGORIES = [
    "Work",
    "School",
    "Finance",
    "Personal",
    "Newsletter",
    "Shopping",
    "Other"
]


def review_emails():

    emails = database.get_emails_to_review(limit=50)

    if not emails:
        print("No emails waiting for review!")
        return

    print(f"\nFound {len(emails)} emails to review.")

    for email in emails:

        print("\n" + "=" * 50)
        print("Title:", email["title"])
        print("Sender:", email["sender"])
        print("Predicted category:", email["category"])

        body = email["body"] or ""
        print("\nEmail preview:")
        print(body[:500])

        print("\nOptions:")
        print("y = Accept prediction")
        print("n = Correct category")
        print("s = Skip email")
        print("q = Quit review")

        choice = input("\nYour choice: ").lower().strip()

        if choice == "q":
            print("Review stopped.")
            break

        elif choice == "s":
            print("Email skipped.")
            continue

        elif choice == "y":

            database.mark_email_reviewed(
                email_uid=email["email_uid"],
                verified_category=email["category"]
            )

            print("Prediction accepted and saved!")

        elif choice == "n":

            print("\nAvailable categories:")

            for i, category in enumerate(CATEGORIES, 1):
                print(f"{i}. {category}")

            category_choice = input(
                "\nEnter category number: "
            ).strip()

            if not category_choice.isdigit():
                print("Invalid choice. Email not changed.")
                continue

            index = int(category_choice) - 1

            if not 0 <= index < len(CATEGORIES):
                print("Invalid choice. Email not changed.")
                continue

            corrected_category = CATEGORIES[index]

            database.correct_email_category(
                email_uid=email["email_uid"],
                corrected_category=corrected_category

            )

            print("Correction saved!")

        else:
            print("Unknown option. Email not changed.")

    print("\nReview session finished.")


if __name__ == "__main__":
    database.create_tables()
    database.ensure_ai_columns()
    review_emails()
