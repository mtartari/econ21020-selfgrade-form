import assignmentData, { activeQuarterSlug, activeCourse } from "./src/data/assignments";
import path from "path";
import { AssignmentType } from "./src/types";

exports.createPages = async function ({ actions }) {
  assignmentData.forEach((assignment: AssignmentType) => {
    // The short URL remains a compatibility alias for the active quarter.
    const routes = [`/${activeQuarterSlug}/${assignment.pageName}`, `/${assignment.pageName}`];
    routes.forEach((route) => actions.createPage({
      path: route,
      component: path.resolve("./src/components/SelfGradeForm.tsx"),
      context: { assignment, journalLink: activeCourse.psetsJournalLink, gradescopeLink: activeCourse.gradescopeCourseLink },
    }));
  });
};
