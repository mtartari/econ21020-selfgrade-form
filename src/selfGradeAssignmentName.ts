// Canvas and Gradescope use the same self-grading assignment naming convention.
export function selfGradeAssignmentName(name: string): string {
  return `${name.replace(/\s+/g, "")}_sf`;
}
