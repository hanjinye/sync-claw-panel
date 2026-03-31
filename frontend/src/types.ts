export type LoginType = "admin" | "user";

export interface AuthUser {
  id: number;
  username: string;
  display_name: string;
  is_active: boolean;
  role: LoginType;
  account_id?: string | null;
}

export interface DashboardCard {
  label: string;
  value: number;
}

export interface DashboardResponse {
  cards: DashboardCard[];
  recent_conversations: ConversationItem[];
  recent_sync_events: SyncEventItem[];
}

export interface PaginatedResponse {
  items: Record<string, unknown>[];
  total: number;
  page: number;
  page_size: number;
}

export interface ConversationItem {
  id: number;
  participant: string;
  account_id?: string | null;
  channel_id?: string | null;
  question: string;
  reply: string;
  created_at: string;
  agent_id?: string | null;
  session_key?: string | null;
  metadata?: Record<string, unknown>;
}

export interface SyncEventItem {
  id: number;
  doc_key: string;
  logical_name: string;
  local_action: string;
  has_conflict: boolean;
  pushed: boolean;
  created_at: string;
  summary?: string | null;
}

export interface MemoryItem {
  id: string;
  text: string;
  category: string;
  scope: string;
  importance: number;
  created_at: string;
  terminal?: string | null;
  client?: string | null;
  metadata?: Record<string, unknown> | string | null;
}

export interface ManualTaskItem {
  id: string;
  title: string;
  prompt: string;
  kind: "manual";
  status: string;
  due_at?: string | null;
  created_at: string;
  updated_at: string;
}

export interface ScheduledTaskItem {
  id: string;
  name: string;
  enabled?: boolean;
  schedule?: Record<string, unknown>;
  sessionTarget?: string;
  wakeMode?: string;
  payload?: Record<string, unknown>;
  createdAtMs?: number;
  updatedAtMs?: number;
}
