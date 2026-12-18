import { useCallback, useEffect, useState } from "react";
import TaskList from "./components/TaskList";
import VoiceInput from "./components/VoiceInput";
import { fetchTasks } from "./services/api";

export default function App() {
  const [tasks, setTasks] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  const loadTasks = useCallback(async () => {
    setIsLoading(true);
    setError("");
    try {
      const data = await fetchTasks();
      setTasks(data);
    } catch (err) {
      setError(err.message || "Failed to load tasks.");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    loadTasks();
  }, [loadTasks]);

  return (
    <main className="container">
      <header className="header">
        <h1>Voice-to-Task Manager</h1>
        <p>Speak a task instruction, review the transcript, and save it automatically.</p>
      </header>

      <VoiceInput onTaskCreated={loadTasks} />
      <TaskList tasks={tasks} isLoading={isLoading} error={error} />
    </main>
  );
}
