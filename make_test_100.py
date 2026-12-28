"""Create 100 diverse rewordings of the 12 fictional FAQ facts."""

import json
from pathlib import Path


FAQ = {
    "fees": ("The annual tuition fee at Sample College is Rs 80,000.", [
        "What is the annual tuition fee?",
        "How much is tuition per year?",
        "What does tuition cost each year?",
        "Please tell me the yearly tuition charge.",
        "What is the total tuition fee for one academic year?",
        "How much do I pay annually for tuition?",
        "State the college tuition fee for a year.",
        "Can you provide the per-year tuition amount?",
        "What tuition amount is charged annually?",
    ]),
    "deadline": ("Applications to Sample College close on 30 June.", [
        "When is the application deadline?",
        "What is the last date to apply?",
        "On what date does admission application end?",
        "Tell me the final application submission date.",
        "Which day is the deadline for applications?",
        "When should I submit my application?",
        "What is the closing date for applications?",
        "By which date must applications be completed?",
    ]),
    "hostel": ("Sample College offers separate hostels on campus, allotted first come, first served.", [
        "Is hostel accommodation available?",
        "Can I stay on campus?",
        "Does the college provide hostels?",
        "Are separate on-campus hostels available?",
        "Is campus accommodation offered?",
        "How are hostel places allocated?",
        "Can students stay in a college hostel?",
        "Does the institution have on-site accommodation?",
    ]),
    "docs": ("Submit your mark sheets, transfer certificate, photo ID and two photographs.", [
        "Which documents are needed for admission?",
        "What papers should I submit?",
        "Please list the required admission documents.",
        "What documents must I upload?",
        "Which certificates are required for admission?",
        "What paperwork does the application require?",
        "Tell me the supporting documents needed.",
        "Which identification documents are required?",
        "What documents should I bring?",
    ]),
    "elig": ("You need Class 12 with Mathematics and at least 60 percent marks.", [
        "What is the eligibility for BSc Computer Science?",
        "Who can apply for BSc CS?",
        "What are the BSc Computer Science eligibility requirements?",
        "Which qualification is required for BSc CS?",
        "Do I need Mathematics for BSc Computer Science?",
        "What marks are needed for BSc Computer Science?",
        "Can you explain the eligibility criteria for BSc CS?",
        "What minimum percentage is required?",
        "Is Class 12 Mathematics required?",
    ]),
    "scholar": ("Merit scholarships are offered to students scoring above 90 percent in Class 12.", [
        "Are scholarships offered?",
        "Is there any financial aid?",
        "How can I get a merit scholarship?",
        "What is the scholarship eligibility requirement?",
        "Do top Class 12 students receive aid?",
        "What percentage qualifies for a scholarship?",
        "Does the college offer merit-based financial aid?",
        "Can you tell me about scholarships?",
        "Who is eligible for the merit scholarship?",
    ]),
    "mode": ("Fill in the online form, upload your documents and pay the application fee.", [
        "How do I apply?",
        "What is the application process?",
        "Explain the admission application procedure.",
        "How can I submit an application?",
        "What steps are needed to apply?",
        "Can you outline the application process?",
        "How should I apply to the college?",
        "What do applicants need to do?",
    ]),
    "appfee": ("The application fee is Rs 500 and is non-refundable.", [
        "What is the application fee?",
        "How much does the form cost?",
        "What is the charge for applying?",
        "Can I get the application fee refunded?",
        "Is the application fee refundable?",
        "What amount must I pay to apply?",
        "Tell me the application payment amount.",
        "How much is the non-refundable form fee?",
    ]),
    "refund": ("Tuition is refunded after a processing charge if you withdraw before classes begin.", [
        "Can I get a fee refund if I withdraw?",
        "What is the refund policy?",
        "Is tuition refundable before classes start?",
        "What happens to my fee if I withdraw before joining?",
        "Is there a processing charge for refunds?",
        "Can I receive a refund before term starts?",
        "Explain the withdrawal and refund policy.",
        "How much is refunded after withdrawal?",
    ]),
    "library": ("The library is open from 8 am to 8 pm on working days.", [
        "What are the library timings?",
        "When is the library open?",
        "What are the operating hours of the library?",
        "What time does the library open and close?",
        "Please tell me the library working hours.",
        "On working days, when can I use the library?",
        "What are weekday library timings?",
        "How long is the library open each working day?",
        "When can students visit the library?",
    ]),
    "placement": ("The placement cell runs training sessions and campus interviews.", [
        "Does the college provide placement support?",
        "Is there a placement cell?",
        "What placement support is available?",
        "Does the institution arrange campus interviews?",
        "How does the placement cell help students?",
        "Are training sessions offered for placements?",
        "Tell me about placement services.",
        "Does the college conduct placement training?",
    ]),
    "lateral": ("Diploma holders may apply for second-year entry, subject to vacant seats.", [
        "Is lateral entry available?",
        "Can diploma holders join in second year?",
        "Can a diploma holder enter the second year?",
        "Are diploma students eligible for lateral entry?",
        "Does the college offer direct second-year admission?",
        "How can a diploma holder apply for year two?",
        "Are vacant seats required for lateral entry?",
        "Can I use a diploma for second-year entry?",
    ]),
}


def main() -> None:
    rows = []
    for topic_id, (answer, questions) in FAQ.items():
        for question in questions:
            rows.append({"topic_id": topic_id, "question": question, "answer": answer})

    # Ensure the test set is exactly 100 records.
    if len(rows) < 100:
        raise RuntimeError(f"Only {len(rows)} generated questions; need 100")
    rows = rows[:100]

    path = Path("data/test_100.jsonl")
    path.write_text(
        "".join(json.dumps(row) + "\n" for row in rows),
        encoding="utf-8",
    )
    print(f"Wrote {len(rows)} test questions to {path}")


if __name__ == "__main__":
    main()
