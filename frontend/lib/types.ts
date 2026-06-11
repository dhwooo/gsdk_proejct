export type MenuNode = {
  id: string;
  label: string;
  panel?: string;
  children?: MenuNode[];
};

export type User = {
  user_id: string;
  name: string;
  card_ids: string[];
  has_face: boolean;
};

export type AuthEvent = {
  seq: number;
  type: string;
  device_id: string;
  user_id: string | null;
  credential: string | null;
  timestamp: string;
};
