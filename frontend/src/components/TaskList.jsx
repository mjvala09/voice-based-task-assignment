import TaskCard from "./TaskCard";

export default function TaskList({ tasks, isLoading, error }) {
  return (
    <section className="card">
      <h2 className="section-title">Tasks ({tasks.length})</h2>

      {isLoading && <div className="empty-state">Loading tasks...</div>}

      {!isLoading && error && <div className="alert alert-error">{error}</div>}

      {!isLoading && !error && tasks.length === 0 && (
        <div className="empty-state">
          No tasks yet. Speak or type a task above to create one.
        </div>
      )}

      {!isLoading && !error && tasks.length > 0 && (
        <div className="task-grid">
          {tasks.map((task) => (
            <TaskCard key={task.id} task={task} />
          ))}
        </div>
      )}
    </section>
  );
}
