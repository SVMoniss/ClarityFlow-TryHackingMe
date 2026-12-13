# ClarityFlow AI Pipeline

Modular requirements engineering pipeline responsible for:
1. Extracting structured requirements with verbatim evidence quotes (`services/extraction.py`, `services/evidence_matching.py`)
2. Detecting vague/ambiguous terms and classifying requirements (`services/classification.py`)
3. Identifying missing scope areas (`services/missing_detection.py`)
4. Generating client clarification questions and executive briefs (`services/question_generator.py`, `services/brief_generator.py`)
