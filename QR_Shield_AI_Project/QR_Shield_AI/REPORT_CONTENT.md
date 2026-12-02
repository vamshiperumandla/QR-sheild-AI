# AI-Based QR Code Phishing Detection and Automated Mitigation System Using Explainable AI

## MSc Cyber Security Project Report (Draft)

### Abstract
QR codes are widely used to share links and initiate digital interactions. Their convenience can conceal deceptive destinations, creating a phishing risk often called quishing. This project proposes QR Shield AI, a defensive prototype that decodes QR images, extracts URL features, classifies URLs using a Random Forest model, presents explainable indicators and quarantines images classified as potentially malicious. The application is implemented in Python with OpenCV, Scikit-learn, Streamlit and SQLite. The bundled dataset is synthetic and supports demonstration only; it cannot establish real-world detection performance. A rigorous research evaluation requires a properly sourced dataset and an independent test set.

### Chapter 1 — Introduction
**Background:** QR codes encode text or URLs in a two-dimensional visual symbol. A user may not know the destination before scanning. Attackers can exploit this gap by placing deceptive QR codes in messages, posters or payment-related contexts.

**Problem statement:** Users need a way to inspect QR destinations before visiting them. A useful defensive tool should decode the QR content, assess URL indicators, explain its decision and take a cautious mitigation action.

**Aim:** Design and implement an explainable AI-assisted QR phishing screening and mitigation prototype.

**Objectives:** QR decoding; URL feature extraction; ML classification; understandable explanations; local quarantine; scan logging; performance evaluation.

**Scope:** This prototype analyses URL text only. It does not browse websites, inspect page content, or guarantee safety.

### Chapter 2 — Literature and Technical Background
QR phishing combines social engineering with QR-based redirection. URL-based detection commonly examines lexical characteristics such as URL length, hostname structure, suspicious terms and IP-address hosts. Random Forest combines multiple decision trees. Explainable AI helps communicate model behavior through global feature importance and local indicators. Such explanations describe model signals, not proof of malicious intent.

### Chapter 3 — System Analysis and Design
**Inputs:** QR image in PNG/JPG/BMP format.  
**Processing:** OpenCV QR decoding → URL feature extraction → Random Forest inference → explanation generation.  
**Outputs:** verdict, probability score, indicator list, scan record and quarantine action.

**Functional requirements:** upload image; decode QR; extract URL; classify; show explanations; quarantine flagged image; view/download history.

**Non-functional requirements:** local processing; understandable interface; reproducible model training; safe handling of untrusted URLs; clear limitations.

### Chapter 4 — Implementation
The project uses Python, OpenCV, Pandas, Scikit-learn, Streamlit and SQLite. `features.py` extracts lexical features. `train_model.py` generates a synthetic demonstration dataset and trains a Random Forest. `app.py` decodes QR images, performs inference, displays explanations, records scans and copies flagged QR images to the quarantine folder. The app never opens the URL.

### Chapter 5 — Testing and Evaluation
Test cases include valid QR images, unreadable images, non-URL payloads, ordinary URLs, suspicious-looking URL strings and repeated scans. Record expected behavior and observed behavior in the final report.

The training script prints a classification report and confusion matrix for the synthetic hold-out split. These numbers are demonstration-only and must not be presented as real-world accuracy. For final evaluation, replace the synthetic dataset with a vetted and licensed dataset, document its source and date, deduplicate it, split by domain/time where possible, and report precision, recall, F1-score, ROC-AUC, confusion matrix and false-positive rate.

### Chapter 6 — Results and Discussion
Insert actual screenshots of the running application and actual evaluation outputs after executing the project. Discuss false positives and false negatives. Explain that lexical features alone are limited: benign URLs may look unusual and phishing URLs may look normal. HTTPS is not proof of legitimacy. Feature importance is global model behavior; the indicator list is a human-readable local analysis, not a causal explanation.

### Chapter 7 — Conclusion and Future Scope
QR Shield AI demonstrates an end-to-end defensive workflow for QR URL screening, ML classification, explainability and local quarantine. Future work includes real-world dataset evaluation, calibrated decision thresholds, domain-age/reputation information from approved sources, stronger local XAI, adversarial robustness testing and integration with enterprise reporting systems.

### References for further reading
- Scikit-learn documentation: https://scikit-learn.org/stable/
- OpenCV documentation: https://docs.opencv.org/
- Streamlit documentation: https://docs.streamlit.io/
- SHAP documentation: https://shap.readthedocs.io/
- OWASP phishing and social engineering guidance: https://owasp.org/

### Appendix — Execution
Follow `README.md` for Windows 11 setup. Add dated screenshots, test-case evidence, model metrics from a valid dataset, and supervisor-required formatting before submission.
