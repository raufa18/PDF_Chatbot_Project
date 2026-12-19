"""Creates data/sample_handbook.pdf - an ORIGINAL, fictional student handbook used for the demo and the tests.
Riverbend University does not exist. Run:  python make_sample_pdf.py
Every section is on its own page, so the page of each fact is known (the evaluation relies on that)."""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

TITLE = "Riverbend University - Undergraduate Student Handbook 2026-27"

PAGES = [
    ("1. Welcome and Contacts", [
        "Welcome to Riverbend University. This handbook explains the rules and services that every undergraduate "
        "student needs to know. Please read it carefully in your first week and keep a copy. If a rule in this "
        "handbook differs from a notice issued later by the Registrar, the later notice applies.",
        ("h", "Contents"),
        ("lines", ["Welcome and Contacts ........ 1", "Academic Calendar ........ 2", "Attendance Policy ........ 3",
                   "Grading and CGPA ........ 4", "Examination Rules ........ 5", "Tuition and Fees ........ 6",
                   "Scholarships and Waivers ........ 7", "Library and IT Services ........ 8",
                   "Student Conduct and Academic Integrity ........ 9",
                   "Graduation, Residence Halls and Health Center ........ 10"]),
        ("h", "Contacts"),
        "The Registrar's Office is in Room 104 of the Administration Building. It is open from Sunday to Thursday, "
        "9:00 am to 4:00 pm, and it is closed on Friday and Saturday. You can write to registrar@riverbend.example. "
        "The Student Welfare Office is in Room 210 and can be reached at welfare@riverbend.example. "
        "The IT Help Desk is on the ground floor of the Library Building.",
    ]),
    ("2. Academic Calendar 2026-27", [
        "The academic year has two semesters, Fall and Spring. The main dates are listed below.",
        ("bullets", [
            "Fall semester classes begin on 7 September 2026.",
            "The last day to add or drop a course in the Fall semester is 18 September 2026.",
            "Fall mid-term examinations are held from 26 October to 6 November 2026.",
            "The last day of Fall classes is 10 December 2026.",
            "Fall final examinations are held from 14 December to 29 December 2026.",
            "The winter break runs from 30 December 2026 to 6 January 2027.",
            "Spring semester classes begin on 10 January 2027.",
            "The last day to add or drop a course in the Spring semester is 22 January 2027.",
            "Spring mid-term examinations are held from 8 March to 19 March 2027.",
            "Spring final examinations are held from 10 May to 26 May 2027.",
        ]),
        "Public holidays announced by the government are also university holidays. Classes lost because of a "
        "holiday are made up on Saturdays, and the Registrar publishes the make-up schedule on the notice board.",
    ]),
    ("3. Attendance Policy", [
        "Regular attendance is required. A student must attend at least 75 percent of the classes held in a course "
        "to be allowed to sit the final examination of that course. Attendance is taken by the course teacher at the "
        "start of every class. A student who enters the classroom more than 15 minutes after the class has started "
        "is marked absent for that class.",
        "Students whose attendance is between 60 and 74 percent may apply to the Registrar for a condonation. The "
        "application must include a medical certificate or another document that proves the reason for the "
        "absence, and it must be accompanied by a condonation fee of 1,500 taka for each course. If the application "
        "is accepted, the student may sit the final examination. A student whose attendance is below 60 percent "
        "cannot be given a condonation and receives the grade F in that course.",
        "A student who has been absent because of illness or a family emergency must submit a leave application to "
        "the department office within 3 working days after returning to class. Students who represent the "
        "university in sports, debates or competitions are marked present for the classes they miss, if they "
        "bring an approval letter signed by the Head of the Department.",
    ]),
    ("4. Grading and CGPA", [
        "Riverbend University uses a 4.00 point grading scale. Marks are converted to letter grades and grade "
        "points as shown in the table below.",
        ("table", [["Letter grade", "Marks", "Grade point"], ["A+", "80-100", "4.00"], ["A", "75-79", "3.75"],
                   ["A-", "70-74", "3.50"], ["B+", "65-69", "3.25"], ["B", "60-64", "3.00"], ["B-", "55-59", "2.75"],
                   ["C+", "50-54", "2.50"], ["C", "45-49", "2.25"], ["D", "40-44", "2.00"], ["F", "Below 40", "0.00"]]),
        "The semester GPA is the sum of (grade point x credit hours) for all courses of the semester, divided by the "
        "total credit hours of those courses. The CGPA is calculated in the same way over all semesters. A student "
        "needs a minimum CGPA of 2.00 to graduate.",
        "A student whose semester GPA falls below 2.00 is placed on academic probation. A student who is on "
        "probation for two semesters in a row is suspended for one semester.",
        "A course in which a student received the grade C, D or F may be retaken, at most twice. The grade earned in "
        "the retaken course replaces the old grade in the CGPA, but it is capped at B+ (3.25).",
    ]),
    ("5. Examination Rules", [
        "Every student must bring the university ID card to the examination hall. Students must be seated 20 minutes "
        "before the examination begins. Mobile phones, smart watches and any other electronic devices are not "
        "allowed in the hall. A calculator may be used only if the question paper says so. A student may enter the "
        "hall up to 30 minutes after the start of the examination, but not later. A student may not leave the hall "
        "during the first 45 minutes.",
        "Results are published within 21 days after the last examination of the semester. A student who is not "
        "satisfied with a result may ask for re-evaluation within 7 days after the result is published. The "
        "re-evaluation fee is 800 taka per course. If the marks change, the fee is returned.",
        "A student who misses an examination because of serious illness may sit a make-up examination. The student "
        "must apply to the Registrar within 5 days of the missed examination and attach a medical certificate "
        "signed by a registered doctor.",
    ]),
    ("6. Tuition and Fees", [
        "The one-time admission fee is 15,000 taka. The tuition fee is 4,500 taka for each credit hour. Every student "
        "also pays a semester fee of 6,000 taka, a library fee of 1,000 taka per semester, and a laboratory fee of "
        "2,000 taka for each laboratory course.",
        "Tuition may be paid in three installments: 50 percent at registration, 25 percent by the end of week 6, and "
        "25 percent by the end of week 11. A late payment fee of 200 taka is charged for each week of delay, up to a "
        "maximum of 2,000 taka. A student who has not paid all dues by the end of week 12 is not allowed to sit the "
        "final examinations.",
        "If a student withdraws from the university after registration, tuition is refunded as follows: 80 percent if "
        "the student withdraws within the first 7 days of the semester, 50 percent if the student withdraws between "
        "day 8 and day 14, and nothing after day 14. The admission fee and the semester fee are never refunded.",
    ]),
    ("7. Scholarships and Waivers", [
        "The merit scholarship gives a 100 percent tuition waiver in the first semester to the top 5 percent of newly "
        "admitted students, ranked by admission test score. After the first semester, waivers depend on the CGPA of "
        "the previous semester: a CGPA of 3.80 or higher earns a 50 percent waiver, and a CGPA from 3.50 to 3.79 "
        "earns a 25 percent waiver.",
        "The Need-Based Fund helps students whose families have limited income. A student whose family income is "
        "below 25,000 taka per month may receive a waiver of up to 40 percent of tuition. Applications must be "
        "submitted to the Student Welfare Office by 30 September, together with an income statement signed by a "
        "local government representative. Need-based support continues only while the student keeps a CGPA of at "
        "least 3.00.",
        "When two brothers or sisters study at Riverbend at the same time, the second one to enroll receives a 10 "
        "percent tuition discount. Any waiver is cancelled in the semester in which a student is found guilty of an "
        "academic offence.",
    ]),
    ("8. Library and IT Services", [
        "The Library is open from 8:00 am to 8:00 pm, Sunday to Thursday, and from 10:00 am to 4:00 pm on Saturday. "
        "It is closed on Friday. A student may borrow up to 5 books at a time for 14 days. A book can be renewed "
        "twice if no other student has reserved it. The fine for an overdue book is 10 taka per book per day. If a "
        "book is lost, the student pays its replacement cost and a processing fee of 500 taka.",
        "The digital library can be used from home by logging in with the student email account.",
        "The campus Wi-Fi network is called Riverbend-Student. Log in with your student email address and password. "
        "Student email addresses have the form studentid@students.riverbend.example. If you forget your password, "
        "reset it on the self-service portal or visit the IT Help Desk with your ID card. Printing in the computer "
        "labs costs 2 taka per page. The computer labs are open until 6:00 pm on weekdays.",
    ]),
    ("9. Student Conduct and Academic Integrity", [
        "Plagiarism means presenting someone else's work as your own. For a first offence the student receives zero "
        "marks for the assignment and a written warning. For a second offence the student fails the course. For a "
        "third offence the student is suspended for one semester. Cheating in an examination leads to the grade F in "
        "the course and a report to the Disciplinary Committee.",
        "Students may use artificial intelligence tools for an assignment only if the course teacher permits it, and "
        "they must say clearly which parts were produced with such a tool.",
        "Harassment of any kind is not tolerated. A complaint can be made to the Student Welfare Committee within 30 "
        "days of the incident, and it is handled confidentially. Ragging in any form is strictly prohibited and "
        "leads to immediate suspension. Every student must carry the ID card on campus.",
    ]),
    ("10. Graduation, Residence Halls and Health Center", [
        "A BSc degree requires the completion of 144 credit hours, including a 3 credit-hour internship and a "
        "final-year project, with a minimum CGPA of 2.00. The programme normally takes 4 years (8 semesters). "
        "Students must finish within 7 years of admission.",
        "Riverbend has separate residence halls for male and female students. A bed in a shared room costs 2,500 "
        "taka per month. A refundable deposit of 5,000 taka is paid when the room is allotted. Residents of the "
        "female hall must be inside by 10:00 pm and residents of the male hall by 11:00 pm.",
        "The Health Center is open from 9:00 am to 5:00 pm on every working day. A consultation with the university "
        "doctor is free for students. In an emergency, call the campus emergency extension 999 at any time.",
    ]),
]


def build(path: str = "data/sample_handbook.pdf") -> None:
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["BodyText"], fontSize=11, leading=15.5, spaceAfter=8)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=17, spaceAfter=10)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=13, spaceBefore=6, spaceAfter=4)
    story = []
    for i, (title, items) in enumerate(PAGES):
        if i:
            story.append(PageBreak())
        story.append(Paragraph(title, h1))
        for it in items:
            if isinstance(it, str):
                story.append(Paragraph(it, body))
            elif it[0] == "h":
                story.append(Paragraph(it[1], h2))
            elif it[0] == "lines":
                story += [Paragraph(l, body) for l in it[1]]
            elif it[0] == "bullets":
                story += [Paragraph("- " + b, body) for b in it[1]]
            elif it[0] == "table":
                t = Table(it[1], colWidths=[4 * cm, 4 * cm, 4 * cm])
                t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                                       ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey)]))
                story += [t, Spacer(1, 10)]

    def frame(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8.5)
        canvas.drawString(2 * cm, A4[1] - 1.3 * cm, TITLE)
        canvas.drawCentredString(A4[0] / 2, 1.2 * cm, f"Page {doc.page}")
        canvas.restoreState()

    Path(path).parent.mkdir(parents=True, exist_ok=True)
    SimpleDocTemplate(path, pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2.2 * cm,
                      bottomMargin=2.0 * cm, title=TITLE, author="Riverbend University (fictional)").build(
        story, onFirstPage=frame, onLaterPages=frame)


if __name__ == "__main__":
    build()
    from pypdf import PdfReader
    n = len(PdfReader("data/sample_handbook.pdf").pages)
    assert n == len(PAGES), f"expected {len(PAGES)} pages but the PDF has {n}: a section overflowed"
    print("created data/sample_handbook.pdf with", n, "pages")
