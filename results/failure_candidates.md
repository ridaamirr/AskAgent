# Failure candidates (pick 3 to explain in the report)

## V2 AskAgent | Q1 | router error
- Question: Dean's List of Honors on what SGPA?
- Reference: 3.50 to 3.99
- Gold sources: ['Academic Rules and Regulations.pdf'] | Retrieved: []
- Route: tool (expected docs) | retries: 0 | verified: False
- Tool: gpa_calculator {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 1, 'faithfulness': 1, 'declined': False, 'reason': 'Answer does not match the reference and lacks supporting evidence.'}

## V2 AskAgent | Q4 | retrieval miss
- Question: When is the last day of classes for Fall 2026 semester?
- Reference: 4th December 2026
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: ['Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Student_Handbook_2026.pdf']
- Route: docs (expected docs) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': True, 'reason': 'Information not found in provided documents.'}

## V2 AskAgent | Q6 | unfaithful answer
- Question: What happens to a current student who qualifies for admission on merit at another campus?
- Reference: They are admitted as a new student.
- Gold sources: ['Academic Rules and Regulations.pdf'] | Retrieved: ['MS_HandBook_2026.pdf', 'Academic Rules and Regulations.pdf', 'Academic Rules and Regulations.pdf', 'Student_Handbook_2026.pdf', 'Student_Handbook_2026.pdf']
- Route: docs (expected docs) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 1, 'faithfulness': 1, 'declined': False, 'reason': 'The candidate incorrectly claims the information is unavailable, while the documents clearly state that a qualifying student is admitted as a new student.'}

## V2 AskAgent | Q8 | wrong answer
- Question: What is the course code for Generative AI ?
- Reference: AI4009
- Gold sources: ['Course Catalogue Computing.pdf'] | Retrieved: ['Course Catalogue Computing.pdf', 'Course Catalogue Computing.pdf', 'Course Catalogue Computing.pdf']
- Route: docs (expected docs) | retries: 0 | verified: True
- Tool: None {}
- Answer: The course code for Generative AI is CS6055 [3].
- Judge: {'correctness': 1, 'faithfulness': 5, 'declined': False, 'reason': 'Answer does not match the reference answer (AI4009) but is supported by the evidence.'}

## V2 AskAgent | Q9 | router error
- Question: Which city provides a limited transport facility to pick and drop students from selected points in the city to the campus?
- Reference: Lahore
- Gold sources: ['Transport and Hostel Facilities.pdf'] | Retrieved: []
- Route: out_of_scope (expected docs) | retries: 0 | verified: None
- Tool: None {}
- Answer: Sorry, I can only help with university rules, fees, the academic calendar, courses, and GPA/date calculations, so I can't help with that question.
- Judge: {'correctness': 1, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate refused to answer, providing no information while the reference answer is Lahore.'}

## V2 AskAgent | Q11 | retrieval miss
- Question: Who is the head of MInG?
- Reference: Dr. Kashif Zafar
- Gold sources: ['LHR Research Projects.pdf'] | Retrieved: ['CFD Research Projects.pdf', 'CFD Research Projects.pdf', 'ISB Research Projects.pdf']
- Route: docs (expected docs) | retries: 0 | verified: True
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 1, 'faithfulness': 1, 'declined': False, 'reason': 'The candidate incorrectly claims the information is unavailable, while the documents do contain the answer (Dr. Kashif Zafar).'}

## V2 AskAgent | Q12 | retrieval miss
- Question: Which Master of Science programs are offered at all campuses of the university?
- Reference: Master of Science (Computer Science), Master of Science (Data Science), and Master of Science (Electrical Engineering).
- Gold sources: ['Programs Offered and Campuses.pdf'] | Retrieved: ['Engineering Programs.pdf', 'ISB Research Projects.pdf', 'Engineering Programs.pdf', 'MS_HandBook_2026.pdf', 'Computing Programs.pdf']
- Route: docs (expected docs) | retries: 2 | verified: True
- Tool: None {}
- Answer: The Master of Science (Computer Engineering) is offered at all campuses of the university. [2]
- Judge: {'correctness': 1, 'faithfulness': 1, 'declined': False, 'reason': 'The answer lists only MS Computer Engineering, which is not supported by the documents and does not match the reference answer listing MS Computer Science, Data Science, and Electrical Engineering.'}

## V2 AskAgent | Q13 | unfaithful answer
- Question: What is the weightage of final defense for Thesis 1?
- Reference: 70% of the total grade
- Gold sources: ['MS_HandBook_2026.pdf'] | Retrieved: ['MS_HandBook_2026.pdf', 'MS_HandBook_2026.pdf', 'MS_HandBook_2026.pdf', 'MS_HandBook_2026.pdf', 'MS_HandBook_2026.pdf']
- Route: docs (expected docs) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 1, 'faithfulness': 1, 'declined': False, 'reason': 'Candidate incorrectly states the information is unavailable despite evidence showing the weightage is 70%.'}

## V2 AskAgent | Q18 | wrong answer
- Question: What are the minimum requirements for a student to register in 'Thesis-I/Project-I'?
- Reference: Earned at least 15 credits; passed the 'Research Methodology' course; CGPA equal to or more than 2.50.
- Gold sources: ['Computing Programs.pdf'] | Retrieved: ['MS_HandBook_2026.pdf', 'MS_HandBook_2026.pdf', 'Computing Programs.pdf']
- Route: docs (expected docs) | retries: 0 | verified: True
- Tool: None {}
- Answer: The minimum requirements for a student to register in 'Thesis-I/Project-I' include:
- Registering the Thesis/Project 1 using the online university portal (i.e., Flex)
- Submitting a formal registration form (see Appendix A) to the MSRC
- Having the registration form duly signed by a supervisor
- Submitting the signed registration form before the start or day-1 of the semester

These requirements are stated in [1] and [2].
- Judge: {'correctness': 1, 'faithfulness': 5, 'declined': False, 'reason': 'Answer omits the required credit, research methodology completion, and CGPA criteria given in the reference, though the listed steps are supported by the evidence.'}

## V2 AskAgent | Q23 | router error
- Question: How much time is left for final exams for Fall 2026 semester?
- Reference: Less than a month
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: ['Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Academic Rules and Regulations.pdf', 'Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf']
- Route: docs (expected both) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 1, 'faithfulness': 1, 'declined': False, 'reason': 'Candidate incorrectly states the information is unavailable, contradicting the evidence that the answer is "Less than a month".'}

## V2 AskAgent | Q24 | router error
- Question: How many weeks will final exams last for Fall 2026 semester?
- Reference: 4 weeks
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: ['Academic Rules and Regulations.pdf', 'Faculty_Handbook_2026.pdf', 'PhD_Handbook_2026_20261022.pdf', 'Faculty_Handbook_2026.pdf', 'MS_HandBook_2026.pdf']
- Route: docs (expected both) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 1, 'faithfulness': 1, 'declined': False, 'reason': 'The candidate did not provide the correct answer (4 weeks) and incorrectly claimed the information was unavailable, contradicting the evidence.'}

## V2 AskAgent | Q25 | router error
- Question: Can I apply for admission right now?
- Reference: No
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: ['Admission and Academic Schedules.pdf', 'Admission Information.pdf', 'IEO.pdf', 'PhD_Handbook_2026_20261022.pdf', 'Admission Information.pdf']
- Route: docs (expected both) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': True, 'reason': 'Candidate correctly declined to answer, stating no information found, which is supported by the evidence.'}

## V3 AskAgent+HyDE | Q1 | router error
- Question: Dean's List of Honors on what SGPA?
- Reference: 3.50 to 3.99
- Gold sources: ['Academic Rules and Regulations.pdf'] | Retrieved: []
- Route: tool (expected docs) | retries: 0 | verified: False
- Tool: gpa_calculator {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 1, 'faithfulness': 1, 'declined': False, 'reason': 'Answer does not match the reference and lacks supporting evidence.'}

## V3 AskAgent+HyDE | Q3 | wrong answer
- Question: Under what circumstances can a student freeze a semester?
- Reference: Iddat, Maternity/Delivery, Death in the immediate family member or Any other subject to acceptance on justified rationale
- Gold sources: ['Academic Rules and Regulations.pdf'] | Retrieved: ['Academic Rules and Regulations.pdf', 'PhD_Handbook_2026_20261022.pdf', 'MS_HandBook_2026.pdf']
- Route: docs (expected docs) | retries: 0 | verified: True
- Tool: None {}
- Answer: A student may apply for deferment (or freezing) of a semester under exceptional circumstances. Such cases shall be recommended by the Graduate Student Committee (GSC) and approved by the Board of Academic Supervisors and Review (BASR). At most two semesters can be frozen during PhD studies, and these may be consecutive semesters. [15.3]
- Judge: {'correctness': 2, 'faithfulness': 5, 'declined': False, 'reason': 'Answer mentions exceptional circumstances but does not list the specific conditions (Iddat, maternity, death, etc.) required for a semester freeze.'}

## V3 AskAgent+HyDE | Q4 | retrieval miss
- Question: When is the last day of classes for Fall 2026 semester?
- Reference: 4th December 2026
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: ['Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Student_Handbook_2026.pdf']
- Route: docs (expected docs) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 1, 'faithfulness': 5, 'declined': False, 'reason': 'Candidate failed to provide the correct date, stating it could not be found.'}

## V3 AskAgent+HyDE | Q6 | unfaithful answer
- Question: What happens to a current student who qualifies for admission on merit at another campus?
- Reference: They are admitted as a new student.
- Gold sources: ['Academic Rules and Regulations.pdf'] | Retrieved: ['MS_HandBook_2026.pdf', 'Academic Rules and Regulations.pdf', 'Academic Rules and Regulations.pdf', 'Student_Handbook_2026.pdf', 'Student_Handbook_2026.pdf']
- Route: docs (expected docs) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 1, 'faithfulness': 1, 'declined': False, 'reason': 'The candidate incorrectly claims the information is unavailable, while the documents clearly state that a qualifying student is admitted as a new student.'}

## V3 AskAgent+HyDE | Q8 | wrong answer
- Question: What is the course code for Generative AI ?
- Reference: AI4009
- Gold sources: ['Course Catalogue Computing.pdf'] | Retrieved: ['Course Catalogue Computing.pdf', 'Course Catalogue Computing.pdf', 'Course Catalogue Computing.pdf']
- Route: docs (expected docs) | retries: 0 | verified: True
- Tool: None {}
- Answer: The course code for Generative AI is CS6055. [2]
- Judge: {'correctness': 1, 'faithfulness': 5, 'declined': False, 'reason': 'The candidate answer gives CS6055, but the reference answer states the course code is AI4009.'}

## V3 AskAgent+HyDE | Q9 | router error
- Question: Which city provides a limited transport facility to pick and drop students from selected points in the city to the campus?
- Reference: Lahore
- Gold sources: ['Transport and Hostel Facilities.pdf'] | Retrieved: []
- Route: out_of_scope (expected docs) | retries: 0 | verified: None
- Tool: None {}
- Answer: Sorry, I can only help with university rules, fees, the academic calendar, courses, and GPA/date calculations, so I can't help with that question.
- Judge: {'correctness': 1, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate refused to answer, providing no information while the reference answer is Lahore.'}

## V3 AskAgent+HyDE | Q12 | retrieval miss
- Question: Which Master of Science programs are offered at all campuses of the university?
- Reference: Master of Science (Computer Science), Master of Science (Data Science), and Master of Science (Electrical Engineering).
- Gold sources: ['Programs Offered and Campuses.pdf'] | Retrieved: ['MS_HandBook_2026.pdf', 'CFD Research Projects.pdf', 'ISB Research Projects.pdf']
- Route: docs (expected docs) | retries: 0 | verified: True
- Tool: None {}
- Answer: The Master of Science (MS) programs offered at all campuses of the university, based on the provided documents, include:

- MS (Computer Science) [3]
- MS (Data Science) [3]
- MS (Electrical Engineering) [3]
- Judge: {'correctness': 5, 'faithfulness': 3, 'declined': False, 'reason': 'The answer lists the same programs as the reference but only cites evidence from one campus, so the claim that they are offered at all campuses is not fully supported.'}

## V3 AskAgent+HyDE | Q13 | router error
- Question: What is the weightage of final defense for Thesis 1?
- Reference: 70% of the total grade
- Gold sources: ['MS_HandBook_2026.pdf'] | Retrieved: []
- Route: out_of_scope (expected docs) | retries: 0 | verified: None
- Tool: None {}
- Answer: Sorry, I can only help with university rules, fees, the academic calendar, courses, and GPA/date calculations, so I can't help with that question.
- Judge: {'correctness': 1, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate refuses to answer a question that is answerable from the documents, providing no correct information.'}

## V3 AskAgent+HyDE | Q18 | retrieval miss
- Question: What are the minimum requirements for a student to register in 'Thesis-I/Project-I'?
- Reference: Earned at least 15 credits; passed the 'Research Methodology' course; CGPA equal to or more than 2.50.
- Gold sources: ['Computing Programs.pdf'] | Retrieved: ['MS_HandBook_2026.pdf', 'MS_HandBook_2026.pdf', 'MS_HandBook_2026.pdf']
- Route: docs (expected docs) | retries: 0 | verified: True
- Tool: None {}
- Answer: To register for 'Thesis-I/Project-I', students must:
- Use the online university portal (Flex) for registration [1, 2].
- Submit a formal registration form (see Appendix A) to the MSRC [1, 2].
- Have the registration form duly signed by a supervisor [1, 2].
- Submit the signed form before the start or day-1 of the semester [1, 2].
Students failing to meet these requirements will not be allowed to register for 'Thesis-I/Project-I' [1, 2].
- Judge: {'correctness': 1, 'faithfulness': 1, 'declined': False, 'reason': 'The candidate answer lists procedural steps for registration, whereas the reference answer specifies academic prerequisites (credits, course, CGPA).'}

## V3 AskAgent+HyDE | Q23 | router error
- Question: How much time is left for final exams for Fall 2026 semester?
- Reference: Less than a month
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: ['Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'PhD_Handbook_2026_20261022.pdf', 'Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf']
- Route: docs (expected both) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': True, 'reason': 'Candidate correctly indicates that the information is not present in the provided documents.'}

## V3 AskAgent+HyDE | Q24 | router error
- Question: How many weeks will final exams last for Fall 2026 semester?
- Reference: 4 weeks
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: ['Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Academic Rules and Regulations.pdf']
- Route: docs (expected both) | retries: 0 | verified: True
- Tool: None {}
- Answer: 2 weeks [3]
- Judge: {'correctness': 1, 'faithfulness': 5, 'declined': False, 'reason': 'The answer differs from the reference answer but is supported by the evidence.'}

## V3 AskAgent+HyDE | Q25 | router error
- Question: Can I apply for admission right now?
- Reference: No
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: []
- Route: out_of_scope (expected both) | retries: 0 | verified: None
- Tool: None {}
- Answer: Sorry, I can only help with university rules, fees, the academic calendar, courses, and GPA/date calculations, so I can't help with that question.
- Judge: {'correctness': 1, 'faithfulness': 1, 'declined': True, 'reason': 'The answer does not match the reference answer and incorrectly refuses to provide the correct information.'}
