function UploadedSyllabus({
  syllabus,
  loading,
  error,
  notice,
  deleting,
  onRefresh,
  onDelete,
}) {
  const subjectCount = syllabus.reduce((count, group) => count + group.subjects.length, 0)

  return (
    <>
      <section className="faculty-welcome faculty-uploaded-welcome">
        <div>
          <p className="faculty-eyebrow">SYLLABUS LIBRARY</p>
          <h1>Uploaded syllabus</h1>
          <p>Review and manage the PDFs available to the student assistant.</p>
        </div>
        <span className="faculty-welcome-icon" aria-hidden="true">▦</span>
      </section>

      <section className="faculty-summary" aria-label="Uploaded syllabus summary">
        <article>
          <span className="faculty-summary-icon" aria-hidden="true">▤</span>
          <div><p>UPLOADED SYLLABI</p><strong>{loading ? '…' : subjectCount}</strong></div>
        </article>
        <article>
          <span className="faculty-summary-icon faculty-summary-icon-purple" aria-hidden="true">▦</span>
          <div><p>SEMESTERS WITH FILES</p><strong>{loading ? '…' : syllabus.length}</strong></div>
        </article>
      </section>

      {error && <p className="faculty-message faculty-message-error" role="alert">{error}</p>}
      {notice && <p className="faculty-message faculty-message-success" role="status">{notice}</p>}

      <section className="faculty-card faculty-manage-card" id="faculty-manage" aria-labelledby="faculty-manage-heading">
        <div className="faculty-section-heading faculty-manage-heading">
          <span className="faculty-section-icon faculty-section-icon-purple" aria-hidden="true">▦</span>
          <div>
            <h2 id="faculty-manage-heading">Syllabus files</h2>
            <p>Uploaded files are indexed and available to the chat assistant.</p>
          </div>
          <button
            className="faculty-refresh-button"
            type="button"
            onClick={onRefresh}
            disabled={loading}
          >
            {loading ? 'Loading…' : 'Refresh'}
          </button>
        </div>

        {loading ? (
          <p className="faculty-list-state">Loading uploaded syllabus…</p>
        ) : syllabus.length === 0 ? (
          <div className="faculty-list-empty">
            <strong>No syllabus PDFs found</strong>
            <p>Upload a PDF from the faculty dashboard or check the backend data folder.</p>
          </div>
        ) : (
          <div className="faculty-semester-list">
            {syllabus.map((group) => (
              <section className="faculty-semester-group" key={group.semester}>
                <h3>{group.semester.replace(/^sem/i, 'Semester ')}</h3>
                {group.subjects.map((item) => {
                  const key = `${group.semester}:${item.subject}`
                  return (
                    <article className="faculty-syllabus-row" key={`${key}:${item.file}`}>
                      <span className="faculty-pdf-icon" aria-hidden="true">PDF</span>
                      <span className="faculty-file-info">
                        <strong>{item.subject}</strong>
                        <small>
                          {item.file}{item.managed ? ' · uploaded here' : ' · found in data folder'}
                        </small>
                      </span>
                      {item.managed ? (
                        <button
                          className="faculty-delete-button"
                          type="button"
                          onClick={() => onDelete(group.semester, item.subject)}
                          disabled={Boolean(deleting)}
                          aria-label={`Delete ${item.subject} from ${group.semester}`}
                        >
                          {deleting === key ? 'Deleting…' : 'Delete'}
                        </button>
                      ) : (
                        <span className="faculty-file-readonly">In data folder</span>
                      )}
                    </article>
                  )
                })}
              </section>
            ))}
          </div>
        )}
      </section>
    </>
  )
}

export default UploadedSyllabus