// Đọc bộ lọc đã lưu của một màn (của mình và bộ lọc dùng chung).
import { useQuery } from '@tanstack/react-query';
import { fetchRows, useDb } from '../../lib/db';

export type SavedFilter<Filters> = {
  id: string;
  owner_id: string;
  name: string;
  filters: Filters;
  is_shared: boolean;
  is_default: boolean;
};

export function useSavedFilters<Filters>(screenCode: string) {
  const supabase = useDb();
  return useQuery({
    queryKey: ['saved-filters', screenCode],
    queryFn: async () => {
      const { rows } = await fetchRows<SavedFilter<Filters>>(
        supabase
          .schema('app')
          .from('saved_filter')
          .select('id, owner_id, name, filters, is_shared, is_default')
          .eq('screen_code', screenCode)
          .order('name'),
      );
      return rows;
    },
  });
}
