// Loại bản ghi (app.note_target.entity_type) và đường dẫn tới bản ghi. Mỗi giai đoạn thêm loại mới ở đây.
export type EntityInfo = { label: string; path: (id: string) => string };

export const ENTITIES: Record<string, EntityInfo> = {
  USER_ACCOUNT: { label: 'Người dùng', path: (id) => `/crm/quan-tri/nguoi-dung/${id}` },
};

export function entityPath(entityType: string | null, id: string | null): string | null {
  const info = entityType ? ENTITIES[entityType] : undefined;
  return info && id ? info.path(id) : null;
}
