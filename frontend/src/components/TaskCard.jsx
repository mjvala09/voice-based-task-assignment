export default function TaskCard({ task }) {
  const priorityClass = `badge-${task.priority || "medium"}`;

  return (
    <article className="task-card">
      <div className="task-card-header">
        <h3 className="task-title">{task.title}</h3>
        <span className={`badge ${priorityClass}`}>{task.priority}</span>
      </div>

      {task.description && (
        <p className="task-description">{task.description}</p>
      )}

      <div className="task-meta">
        <span>
          <strong>Assignee:</strong> {task.assignee_name}
        </span>
        <span>
          <strong>Due Date:</strong> {task.due_date || "Not set"}
        </span>
        <span>
          <strong>Task ID:</strong> {task.id}
        </span>
      </div>
    </article>
  );
}
