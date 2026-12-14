#Joshua Wilson
#CIS261
#VIBE Coding

import os
import sys
from dataclasses import dataclass, field

DATA_FILE = "student_grades.txt"


def calculate_average(scores):
    if len(scores) != 3:
        raise ValueError("Each student must have exactly three test scores.")
    return sum(scores) / len(scores)


def calculate_grade(average):
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


@dataclass
class Student:
    name: str
    student_id: str
    test_scores: list[float]
    average: float = field(init=False)
    grade: str = field(init=False)

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Student name cannot be blank.")
        if not isinstance(self.student_id, str) or not self.student_id.strip():
            raise ValueError("Student ID cannot be blank.")
        if "|" in self.name or "|" in self.student_id:
            raise ValueError("Name and ID cannot contain the | character.")
        if (
            not isinstance(self.test_scores, list)
            or len(self.test_scores) != 3
            or any(
                isinstance(score, bool)
                or not isinstance(score, (int, float))
                or not 0 <= score <= 100
                for score in self.test_scores
            )
        ):
            raise ValueError("A student must have three scores from 0 to 100.")

        self.name = self.name.strip()
        self.student_id = self.student_id.strip()
        self.test_scores = [round(score, 2) for score in self.test_scores]
        self.average = calculate_average(self.test_scores)
        self.grade = calculate_grade(self.average)


def load_students(filename=DATA_FILE):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            lines = file.readlines()
    except FileNotFoundError:
        return []

    records = []
    student_ids = set()
    for line_number, line in enumerate(lines, start=1):
        fields = line.rstrip("\r\n").split("|")
        if len(fields) != 7:
            raise ValueError(
                f"Line {line_number} must contain seven pipe-delimited fields."
            )

        name, student_id = fields[:2]
        try:
            scores = [float(value) for value in fields[2:5]]
            saved_average = float(fields[5])
        except ValueError as error:
            raise ValueError(f"Line {line_number} contains an invalid score.") from error

        try:
            student = Student(name, student_id, scores)
        except ValueError as error:
            raise ValueError(f"Line {line_number} contains invalid student data.") from error

        if saved_average != float(f"{student.average:.2f}") or fields[6] != student.grade:
            raise ValueError(
                f"Line {line_number} has an average or grade that does not match its scores."
            )

        normalized_id = student.student_id.casefold()
        if normalized_id in student_ids:
            raise ValueError(f"Line {line_number} has a duplicate student ID.")
        student_ids.add(normalized_id)
        records.append(student)
    return records


def save_students(records, filename=DATA_FILE):
    with open(filename, "w", encoding="utf-8") as file:
        for student in records:
            fields = [
                student.name,
                student.student_id,
                *(f"{score:.2f}" for score in student.test_scores),
                f"{student.average:.2f}",
                student.grade,
            ]
            file.write("|".join(fields) + "\n")


def add_student(records):
    name = input("Enter student name: ").strip()
    while not name or "|" in name:
        print("Name cannot be blank or contain the | character.")
        name = input("Enter student name: ").strip()

    student_id = input("Enter student ID: ").strip()
    while not student_id or "|" in student_id or any(
        student.student_id.casefold() == student_id.casefold()
        for student in records
    ):
        if not student_id:
            print("Student ID cannot be blank.")
        elif "|" in student_id:
            print("Student ID cannot contain the | character.")
        else:
            print("That student ID is already in use.")
        student_id = input("Enter student ID: ").strip()

    scores = []
    for test_number in range(1, 4):
        while True:
            score_text = input(f"Enter Test {test_number} score (0-100): ").strip()
            try:
                score = float(score_text)
            except ValueError:
                print("Enter a number from 0 to 100.")
                continue

            if not 0 <= score <= 100:
                print("Score must be from 0 to 100.")
                continue
            scores.append(score)
            break

    student = Student(name, student_id, scores)
    records.append(student)
    return student


def display_student(student):
    return [
        student.name,
        student.student_id,
        *(f"{score:.2f}" for score in student.test_scores),
        f"{student.average:.2f}",
        student.grade,
    ]


def view_students(records):
    if not records:
        print("No student records found.")
        return

    headers = ["Name", "ID", "Test 1", "Test 2", "Test 3", "Average", "Grade"]
    rows = [display_student(student) for student in records]
    widths = [
        max(len(header), *(len(row[index]) for row in rows))
        for index, header in enumerate(headers)
    ]
    print(" | ".join(header.ljust(widths[index]) for index, header in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(" | ".join(value.ljust(widths[index]) for index, value in enumerate(row)))


def display_class_statistics(records):
    if not records:
        print("No student records available for class statistics.")
        return

    highest = max(records, key=lambda student: student.average)
    lowest = min(records, key=lambda student: student.average)
    class_average = sum(student.average for student in records) / len(records)
    print(f"Highest average: {highest.average:.2f} ({highest.name})")
    print(f"Lowest average:  {lowest.average:.2f} ({lowest.name})")
    print(f"Class average:   {class_average:.2f}")


def search_students(records):
    search_name = input("Enter the student name to search for: ").strip().casefold()
    matches = [
        student for student in records
        if search_name == student.name.casefold()
    ]
    if not matches:
        print("No matching students found.")
        return

    view_students(matches)


def read_menu_choice():
    prompt = "Choose 1-4, or press ESC to exit: "
    if not sys.stdin.isatty():
        return input(prompt).strip()

    print(prompt, end="", flush=True)
    if os.name == "nt":
        import msvcrt

        choice = msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        original_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            choice = sys.stdin.read(1)
        finally:
            termios.tcsetattr(
                file_descriptor, termios.TCSADRAIN, original_settings
            )
    print()
    return choice


def main():
    try:
        records = load_students()
    except (OSError, ValueError) as error:
        print(f"Unable to load student records from {DATA_FILE}: {error}")
        return

    print(f"Loaded {len(records)} student record(s).")
    while True:
        print("\nStudent Records")
        print("1. Add student")
        print("2. View all students")
        print("3. Display class statistics")
        print("4. Search by student name")
        choice = read_menu_choice()

        if choice == "1":
            student = add_student(records)
            try:
                save_students(records)
            except OSError as error:
                print(
                    f"{student.name}'s record was added but could not be saved "
                    f"to {DATA_FILE}: {error}"
                )
            else:
                print(f"{student.name}'s record was added and saved.")
        elif choice == "2":
            view_students(records)
        elif choice == "3":
            display_class_statistics(records)
        elif choice == "4":
            search_students(records)
        elif choice in ("\x1b", "ESC", "esc"):
            try:
                save_students(records)
            except OSError as error:
                print(f"Unable to save student records to {DATA_FILE}: {error}")
            print("Goodbye.")
            break
        else:
            print("Invalid option. Choose 1, 2, 3, or 4, or press ESC.")


if __name__ == "__main__":
    main()