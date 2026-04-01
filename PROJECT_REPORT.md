# CSE 3243 Web Programming Lab - Mini Project Report

## Project Title
Integrated Civic & Society Infrastructure Management System (CivicSphere)

## Submitted By
- ABC - 23 - 200905200
- XYZ - 24 - 200905202
- Section XX

## Under the Guidance of
XXXXXXXX and YYYYYYY  
School of Computer Engineering  
Manipal Institute of Technology, Manipal, Karnataka - 576104  
2025-26

## Acknowledgement
We express sincere gratitude to our instructors for guidance and support throughout this project.  
This work is inspired by real-world civic complaint systems and enhanced with AI techniques from NLP and Computer Vision.

## Abstract
- **Project Overview:** Django + React platform for complaint management and decision automation.
- **Key Objectives:** classification, duplicate detection, image validation, transparent tracking.
- **Methodologies:** TF-IDF + Logistic Regression, SBERT similarity, MobileNetV2 image validation.

## Table of Contents
1. Introduction
2. Literature Review
3. Methodology
4. System Architecture
5. Implementation Details
6. User Experience and Interface Design
7. Testing and Validation
8. Results and Discussion
9. Future Work and Recommendations
10. Conclusion
11. References

## 1. Introduction
Traditional complaint handling in residential spaces is mostly manual and fragmented. CivicSphere centralizes complaint intake, AI-based validation, and backend routing into a single workflow.

## 2. Literature Review
- Existing systems usually solve only one part (classification or dashboarding).
- Few systems combine duplicate detection + image validation + automated work ordering.
- CivicSphere addresses this integration gap.

## 3. Methodology
- Agile development with iterative integration.
- MVC-style backend with REST APIs.
- ML pipeline embedded into complaint processing.

## 4. System Architecture
- **Frontend:** complaint form, result page, dashboard, chatbot.
- **Backend:** Django REST APIs, persistence, decision orchestration.
- **ML layer:** classifier, duplicate detection, image validator, technician/work-order logic.

## 5. Implementation Details

### 5.1 Complaint Classification
- TF-IDF + Logistic Regression in `ml/classifier.py`.
- Categories: Water, Garbage, Electricity, Road, Sewage, Other.

### 5.2 Duplicate Detection
- SBERT cosine similarity in `ml/duplicate.py`.
- Automatic TF-IDF fallback if SBERT is unavailable.

### 5.3 Image Validation
- MobileNetV2 CNN in `ml/image_validator.py`.
- Heuristic fallback if TensorFlow runtime is unavailable.

### 5.4 Chatbot Assistance
- Rule-based responses in `ml/chatbot.py`.
- API endpoint: `POST /api/chatbot/`.

### 5.5 Work Order Automation
- Structured work order text generation in `ml/work_order.py`.
- Technician assignment in `ml/technician.py`.

### 5.6 APIs
- `POST /api/complaint/`
- `GET /api/complaints/`
- `GET /api/complaint/{id}/`
- `PATCH /api/complaint/{id}/status/`
- `POST /api/validate/duplicate/`
- `POST /api/validate/image/`
- `POST /api/chatbot/`

## 6. User Experience and Interface Design
- React app in `frontend/src/App.js`.
- Includes complaint form, pre-submit validation, result display, dashboard, and chatbot panel.

## 7. Testing and Validation
- Backend tests in `complaints/tests.py`.
- Frontend test in `frontend/src/App.test.js`.
- Additional ML smoke test in `test_ml.py`.

## 8. Results and Discussion
- Faster intake-to-assignment flow via automation.
- Reduced manual triage overhead through classification and duplicate checks.
- Better transparency through status tracking and generated work orders.

## 9. Future Work and Recommendations
- Add full auth workflow (resident/admin dashboards).
- Introduce larger real-world datasets for improved model robustness.
- Add mobile app and predictive complaint trend analytics.

## 10. Conclusion
CivicSphere demonstrates how combining NLP, semantic similarity, and vision validation with a Django pipeline can improve civic complaint handling efficiency and traceability.

## 11. References
- Django documentation
- scikit-learn documentation
- Sentence Transformers documentation
- TensorFlow/Keras documentation
