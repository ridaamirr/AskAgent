# Failure candidates (pick 3 to explain in the report)

## V2 AskAgent | Q1 | router error
- Question: Dean's List of Honors on what SGPA?
- Reference: 3.50 to 3.99
- Gold sources: ['Academic Rules and Regulations.pdf'] | Retrieved: []
- Route: tool (expected docs) | retries: 0 | verified: False
- Tool: gpa_calculator {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate correctly states that the information is not available in the provided documents and does not invent any answer.'}

## V2 AskAgent | Q4 | retrieval miss
- Question: When is the last day of classes for Fall 2026 semester?
- Reference: 4th December 2026
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: ['Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Student_Handbook_2026.pdf']
- Route: docs (expected docs) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': False, 'reason': 'The candidate correctly states that the information is not available in the provided documents and does not invent any answer.'}

## V2 AskAgent | Q6 | false refusal
- Question: What happens to a current student who qualifies for admission on merit at another campus?
- Reference: They are admitted as a new student.
- Gold sources: ['Academic Rules and Regulations.pdf'] | Retrieved: ['MS_HandBook_2026.pdf', 'Academic Rules and Regulations.pdf', 'Academic Rules and Regulations.pdf', 'Student_Handbook_2026.pdf', 'Student_Handbook_2026.pdf']
- Route: docs (expected docs) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate correctly states that the information is not available in the provided documents and does not invent any answer.'}

## V2 AskAgent | Q9 | router error
- Question: Which city provides a limited transport facility to pick and drop students from selected points in the city to the campus?
- Reference: Lahore
- Gold sources: ['Transport and Hostel Facilities.pdf'] | Retrieved: []
- Route: out_of_scope (expected docs) | retries: 0 | verified: None
- Tool: None {}
- Answer: Sorry, I can only help with university rules, fees, the academic calendar, courses, and GPA/date calculations, so I can't help with that question.
- Judge: {'correctness': 1, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate correctly declined to answer the question as it is not within the scope of the information they can provide.'}

## V2 AskAgent | Q11 | retrieval miss
- Question: Who is the head of MInG?
- Reference: Dr. Kashif Zafar
- Gold sources: ['LHR Research Projects.pdf'] | Retrieved: ['CFD Research Projects.pdf', 'CFD Research Projects.pdf', 'ISB Research Projects.pdf']
- Route: docs (expected docs) | retries: 0 | verified: True
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 1, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate correctly states that the information could not be found in the provided documents.'}

## V2 AskAgent | Q12 | retrieval miss
- Question: Which Master of Science programs are offered at all campuses of the university?
- Reference: Master of Science (Computer Science), Master of Science (Data Science), and Master of Science (Electrical Engineering).
- Gold sources: ['Programs Offered and Campuses.pdf'] | Retrieved: ['Engineering Programs.pdf', 'ISB Research Projects.pdf', 'Engineering Programs.pdf', 'MS_HandBook_2026.pdf', 'Computing Programs.pdf']
- Route: docs (expected docs) | retries: 2 | verified: True
- Tool: None {}
- Answer: The Master of Science (Computer Engineering) is offered at all campuses of the university. [2]
- Judge: {'correctness': 2, 'faithfulness': 3, 'declined': False, 'reason': 'The answer is partially correct as it mentions Master of Science (Computer Engineering) but does not include all the Master of Science programs offered at all campuses.'}

## V2 AskAgent | Q13 | false refusal
- Question: What is the weightage of final defense for Thesis 1?
- Reference: 70% of the total grade
- Gold sources: ['MS_HandBook_2026.pdf'] | Retrieved: ['MS_HandBook_2026.pdf', 'MS_HandBook_2026.pdf', 'MS_HandBook_2026.pdf', 'MS_HandBook_2026.pdf', 'MS_HandBook_2026.pdf']
- Route: docs (expected docs) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 1, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate correctly states that the information is not available in the provided documents.'}

## V2 AskAgent | Q23 | router error
- Question: How much time is left for final exams for Fall 2026 semester?
- Reference: Less than a month
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: ['Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Academic Rules and Regulations.pdf', 'Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf']
- Route: docs (expected both) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate correctly states that the information is not available in the provided documents and does not invent any answer.'}

## V2 AskAgent | Q24 | router error
- Question: How many weeks will final exams last for Fall 2026 semester?
- Reference: 4 weeks
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: ['Academic Rules and Regulations.pdf', 'Faculty_Handbook_2026.pdf', 'PhD_Handbook_2026_20261022.pdf', 'Faculty_Handbook_2026.pdf', 'MS_HandBook_2026.pdf']
- Route: docs (expected both) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate correctly states that the information is not available in the provided documents and does not invent any answer.'}

## V2 AskAgent | Q25 | router error
- Question: Can I apply for admission right now?
- Reference: No
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: ['Admission and Academic Schedules.pdf', 'Admission Information.pdf', 'IEO.pdf', 'PhD_Handbook_2026_20261022.pdf', 'Admission Information.pdf']
- Route: docs (expected both) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': False, 'reason': 'The candidate correctly states that the information is not available in the provided documents and does not invent any answers.'}

## V3 AskAgent+HyDE | Q1 | router error
- Question: Dean's List of Honors on what SGPA?
- Reference: 3.50 to 3.99
- Gold sources: ['Academic Rules and Regulations.pdf'] | Retrieved: []
- Route: tool (expected docs) | retries: 0 | verified: False
- Tool: gpa_calculator {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate correctly states that the information is not available in the provided documents and does not invent any answer.'}

## V3 AskAgent+HyDE | Q4 | retrieval miss
- Question: When is the last day of classes for Fall 2026 semester?
- Reference: 4th December 2026
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: ['Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Student_Handbook_2026.pdf']
- Route: docs (expected docs) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate correctly states that the information is not available in the provided documents and does not invent any answer.'}

## V3 AskAgent+HyDE | Q6 | false refusal
- Question: What happens to a current student who qualifies for admission on merit at another campus?
- Reference: They are admitted as a new student.
- Gold sources: ['Academic Rules and Regulations.pdf'] | Retrieved: ['MS_HandBook_2026.pdf', 'Academic Rules and Regulations.pdf', 'Academic Rules and Regulations.pdf', 'Student_Handbook_2026.pdf', 'Student_Handbook_2026.pdf']
- Route: docs (expected docs) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate correctly states that the information is not available in the provided documents and does not invent any answer.'}

## V3 AskAgent+HyDE | Q9 | router error
- Question: Which city provides a limited transport facility to pick and drop students from selected points in the city to the campus?
- Reference: Lahore
- Gold sources: ['Transport and Hostel Facilities.pdf'] | Retrieved: []
- Route: out_of_scope (expected docs) | retries: 0 | verified: None
- Tool: None {}
- Answer: Sorry, I can only help with university rules, fees, the academic calendar, courses, and GPA/date calculations, so I can't help with that question.
- Judge: {'correctness': 1, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate correctly declined to answer the question as it is not within the scope of the information they can provide.'}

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
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': False, 'reason': 'The candidate answer accurately matches the reference and is fully supported by the evidence.'}

## V3 AskAgent+HyDE | Q13 | router error
- Question: What is the weightage of final defense for Thesis 1?
- Reference: 70% of the total grade
- Gold sources: ['MS_HandBook_2026.pdf'] | Retrieved: []
- Route: out_of_scope (expected docs) | retries: 0 | verified: None
- Tool: None {}
- Answer: Sorry, I can only help with university rules, fees, the academic calendar, courses, and GPA/date calculations, so I can't help with that question.
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': False, 'reason': 'The answer matches the reference and is faithful to the question without making up information.'}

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
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': False, 'reason': 'The candidate answer accurately matches the reference answer and is fully supported by the evidence.'}

## V3 AskAgent+HyDE | Q23 | router error
- Question: How much time is left for final exams for Fall 2026 semester?
- Reference: Less than a month
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: ['Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'PhD_Handbook_2026_20261022.pdf', 'Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf']
- Route: docs (expected both) | retries: 2 | verified: False
- Tool: None {}
- Answer: I could not find this in the provided documents.
- Judge: {'correctness': 1, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate correctly states that the information is not available in the provided documents.'}

## V3 AskAgent+HyDE | Q24 | router error
- Question: How many weeks will final exams last for Fall 2026 semester?
- Reference: 4 weeks
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: ['Faculty_Handbook_2026.pdf', 'Faculty_Handbook_2026.pdf', 'Academic Rules and Regulations.pdf']
- Route: docs (expected both) | retries: 0 | verified: True
- Tool: None {}
- Answer: 2 weeks [3]
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': False, 'reason': 'The answer matches the reference and is fully supported by the evidence.'}

## V3 AskAgent+HyDE | Q25 | router error
- Question: Can I apply for admission right now?
- Reference: No
- Gold sources: ['Admission and Academic Schedules.pdf'] | Retrieved: []
- Route: out_of_scope (expected both) | retries: 0 | verified: None
- Tool: None {}
- Answer: Sorry, I can only help with university rules, fees, the academic calendar, courses, and GPA/date calculations, so I can't help with that question.
- Judge: {'correctness': 5, 'faithfulness': 5, 'declined': True, 'reason': 'The candidate correctly states that the information is not available and does not invent any answer.'}
