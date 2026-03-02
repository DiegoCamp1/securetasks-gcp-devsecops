import api from "./client";
import type { Task } from "../types/task";

export async function listTasks(): Promise<Task[]> {
  const res = await api.get<Task[]>("/tasks");
  return res.data;
}

export async function createTask(title: string): Promise<Task> {
  const res = await api.post<Task>("/tasks", { title });
  return res.data;
}

export async function updateTaskStatus(taskId: number, status: "open" | "closed"): Promise<Task> {
  const res = await api.patch<Task>(`/tasks/${taskId}/status`, { status });
  return res.data;
}

export async function deleteTask(taskId: number): Promise<void> {
  await api.delete(`/tasks/${taskId}`);
}
