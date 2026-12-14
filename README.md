# CIS261_WK10_VIBE

A command-line student records program. Each record includes a student name,
string ID, three test scores, calculated average, and letter grade in a `Student`
class. Add multiple students in one run, view all records in a table, display
class statistics, or search by name (case-insensitive). Scores are shown and
saved to two decimal places. Scores must be from 0 to 100; grades are A
(90-100), B (80-89), C (70-79), D (60-69), or F (below 60). Press ESC at the menu to exit.
Records load from and save to `student_grades.txt` in the current directory.
Each record uses the format `name|id|test1|test2|test3|average|grade`.

Run with Python:

```sh
python VIBE.py
```