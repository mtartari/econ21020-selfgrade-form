import type { AssignmentType } from "../types";
import active from "./active-quarter.json";
import winter2027 from "./Winter2027/assignments";
import winter2027Course from "./Winter2027/course.json";

// Register additional quarter directories here when they are ready.
type QuarterConfig = { assignments: AssignmentType[]; course: { canvasCourseLink: string; psetsJournalLink: string; gradescopeCourseLink: string } };
const quarters: Record<string, QuarterConfig> = { Winter2027: { assignments: winter2027, course: winter2027Course } };
export const activeQuarter = active.quarter;
if (!Object.prototype.hasOwnProperty.call(quarters, activeQuarter)) {
  throw new Error(`No assignment configuration registered for ${activeQuarter}`);
}
export const activeQuarterSlug = activeQuarter.replace(/([A-Za-z]+)(\d{4})$/, "$1-$2").toLowerCase();
export const activeCourse = quarters[activeQuarter].course;
export default quarters[activeQuarter].assignments;
