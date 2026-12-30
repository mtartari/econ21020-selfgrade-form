export interface QuestionType {
  name: string;
  points: number;
  label?: string;
  optional?: boolean;
}

export interface AssignmentType {
  name: string;
  gradescopeLink: string;
  solutionsLink: string;
  pageName: string;
  questions: QuestionType[];
}
