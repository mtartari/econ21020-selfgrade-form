import React from 'react';
import { Link } from "gatsby"
import assignmentData, { activeQuarterSlug, activeCourse } from "../data/assignments"
import * as indexStyles from "../styles/indexStyles.module.css"
import ExternalLink from "../components/externalLink"
import { AssignmentType } from '../types';
import { selfGradeAssignmentName } from '../selfGradeAssignmentName';

export default function Home() {
  return (
    <div className={indexStyles.indexWrapper}>
      <div className={indexStyles.title}>
        ECON 21020 Self-Grade Form
      </div>

      <div className={indexStyles.description}>
        To learn more about how self-grades work, check out <ExternalLink href={activeCourse.canvasCourseLink}>the course website</ExternalLink>
      </div>

      <div>
      <table className={`table table-striped table-hover ${indexStyles.homeworkTable}`}>
        <thead className={`thead-dark ${indexStyles.tableHeader}`}>
          <th>Assignment</th>
          <th>Submit through Canvas</th>
          <th>Solutions</th>
        </thead>
        <tbody>
          {assignmentData.map((assignment: AssignmentType) =>
              <tr>
                <td>
                  <Link to={`/${activeQuarterSlug}/${assignment.pageName}`}>
                    {assignment.name}
                  </Link>
                </td>
                <td>
                  <ExternalLink href={activeCourse.canvasCourseLink}>Canvas</ExternalLink> → Assignments → {selfGradeAssignmentName(assignment.name)}
                </td>
                <td>
                  <ExternalLink href={assignment.solutionsLink}>
                      Solutions
                  </ExternalLink>
                </td>
              </tr>
          )}
        </tbody>
      </table>
      </div>
    </div>
  )
}