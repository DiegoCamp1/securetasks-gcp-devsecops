export type Task = {
  id: number;
  title: string;
  status: "open" | "closed";
  owner_id: number;
  created_at: string;
  updated_at: string;
};
