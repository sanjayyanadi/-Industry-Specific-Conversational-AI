"""Writes a FICTIONAL sample dataset so the pipeline can be tested.
Replace data/faq.csv with real data you are allowed to use before reporting results."""
import csv

# (topic_id, question 1, question 2, answer)
ROWS = [
 ("fees","What is the annual tuition fee?","How much is tuition per year?","The annual tuition fee at Sample College is Rs 80,000."),
 ("deadline","When is the last date to apply?","What is the application deadline?","Applications to Sample College close on 30 June."),
 ("hostel","Is hostel accommodation available?","Can I stay on campus?","Sample College offers separate hostels on campus, allotted first come, first served."),
 ("docs","Which documents are needed for admission?","What papers should I submit?","Submit your mark sheets, transfer certificate, photo ID and two photographs."),
 ("elig","What is the eligibility for BSc Computer Science?","Who can apply for BSc CS?","You need Class 12 with Mathematics and at least 60 percent marks."),
 ("scholar","Are scholarships offered?","Is there any financial aid?","Merit scholarships are offered to students scoring above 90 percent in Class 12."),
 ("mode","How do I apply?","What is the application process?","Fill in the online form, upload your documents and pay the application fee."),
 ("appfee","What is the application fee?","How much does the form cost?","The application fee is Rs 500 and is non-refundable."),
 ("refund","Can I get a fee refund if I withdraw?","What is the refund policy?","Tuition is refunded after a processing charge if you withdraw before classes begin."),
 ("library","What are the library timings?","When is the library open?","The library is open from 8 am to 8 pm on working days."),
 ("placement","Does the college provide placement support?","Is there a placement cell?","The placement cell runs training sessions and campus interviews."),
 ("lateral","Is lateral entry available?","Can diploma holders join in second year?","Diploma holders may apply for second-year entry, subject to vacant seats."),
]

with open("data/faq.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["topic_id", "question", "answer"])
    for t, q1, q2, a in ROWS:
        w.writerows([[t, q1, a], [t, q2, a]])
