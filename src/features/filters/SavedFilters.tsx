// CHUNG-19 · Bộ lọc yêu thích: lưu bộ lọc đang dùng, đặt mặc định, riêng hay dùng chung (bảng app.saved_filter).
import { useState } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { useAuth } from '../../lib/auth/authContext';
import { rpc, useDb } from '../../lib/db';
import { useAccess } from '../../nav/AccessContext';
import { Button, IconButton } from '../../ui/Button';
import { Alert } from '../../ui/Feedback';
import { TextField } from '../../ui/Field';
import { Icon } from '../../ui/icons';
import { Dialog, Popover } from '../../ui/Overlays';
import { useToast } from '../../ui/toastContext';
import { useSavedFilters, type SavedFilter } from './useSavedFilters';

const CHECK = 'size-[18px] accent-[var(--hmt-action)]';

export function SavedFiltersMenu<Filters>({
  screenCode,
  current,
  onApply,
}: {
  screenCode: string;
  /** Bộ lọc đang dùng trên màn. */
  current: Filters;
  onApply: (filters: Filters) => void;
}) {
  const supabase = useDb();
  const { claims } = useAuth();
  const access = useAccess();
  const queryClient = useQueryClient();
  const toast = useToast();
  const saved = useSavedFilters<Filters>(screenCode);
  const [menuOpen, setMenuOpen] = useState(false);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [name, setName] = useState('');
  const [isDefault, setIsDefault] = useState(false);
  const [isShared, setIsShared] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [nameError, setNameError] = useState<string | null>(null);
  // Luật tạm (chờ anh Trường chốt): chỉ quản trị viên lưu bộ lọc dùng chung; cơ sở dữ liệu cũng chặn.
  const canShare = access.can('ADMIN', 'SUA');
  const refresh = () => queryClient.invalidateQueries({ queryKey: ['saved-filters', screenCode] });

  const save = async () => {
    if (name.trim() === '') {
      setNameError('Hãy đặt tên cho bộ lọc.');
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await rpc(supabase, 'save_filter', {
        p_screen_code: screenCode,
        p_name: name,
        p_filters: current,
        p_is_shared: isShared,
        p_is_default: isDefault,
      });
      await refresh();
      setDialogOpen(false);
      toast({ title: `Đã lưu bộ lọc “${name.trim()}”` });
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Chưa lưu được bộ lọc.');
    } finally {
      setBusy(false);
    }
  };

  const remove = async (filter: SavedFilter<Filters>) => {
    try {
      await rpc(supabase, 'remove_filter', { p_id: filter.id });
      await refresh();
      toast({ title: `Đã bỏ bộ lọc “${filter.name}”` });
    } catch (cause) {
      toast({
        tone: 'danger',
        title: cause instanceof Error ? cause.message : 'Chưa bỏ được bộ lọc.',
      });
    }
  };

  const list = saved.data ?? [];
  return (
    <>
      <Popover
        open={menuOpen}
        onOpenChange={setMenuOpen}
        align="end"
        className="w-72"
        trigger={<Button icon="star">Yêu thích</Button>}
      >
        <div className="flex flex-col gap-2">
          <p className="text-label font-medium">Bộ lọc đã lưu</p>
          {list.length === 0 && <p className="text-fg-muted">Chưa có bộ lọc nào được lưu.</p>}
          <ul className="flex flex-col">
            {list.map((filter) => (
              <li key={filter.id} className="flex items-center gap-1">
                <button
                  type="button"
                  onClick={() => {
                    onApply(filter.filters);
                    setMenuOpen(false);
                  }}
                  className="focus-ring flex min-h-9 min-w-0 flex-1 items-center gap-2 rounded-sm px-2 text-left hover:bg-hover-overlay max-md:min-h-11"
                >
                  <span className="min-w-0 flex-1 truncate">{filter.name}</span>
                  {filter.is_default && (
                    <span className="text-caption text-fg-muted">Mặc định</span>
                  )}
                  {filter.is_shared && (
                    <span className="text-caption text-fg-muted">Dùng chung</span>
                  )}
                </button>
                {(filter.owner_id === claims?.userId || canShare) && (
                  <IconButton
                    icon="trash"
                    label={`Bỏ bộ lọc ${filter.name}`}
                    onClick={() => void remove(filter)}
                  />
                )}
              </li>
            ))}
          </ul>
          <Button
            icon="plus"
            onClick={() => {
              setMenuOpen(false);
              setName('');
              setIsDefault(false);
              setIsShared(false);
              setError(null);
              setNameError(null);
              setDialogOpen(true);
            }}
          >
            Lưu bộ lọc đang dùng
          </Button>
        </div>
      </Popover>

      <Dialog
        open={dialogOpen}
        onOpenChange={(next) => !busy && setDialogOpen(next)}
        title="Lưu bộ lọc yêu thích"
        description="Lưu các điều kiện lọc đang dùng để lần sau mở lại bằng một lần bấm. Lưu trùng tên thì ghi đè."
        footer={
          <>
            <Button onClick={() => setDialogOpen(false)} disabled={busy}>
              Huỷ
            </Button>
            <Button variant="primary" loading={busy} onClick={() => void save()}>
              Lưu bộ lọc
            </Button>
          </>
        }
      >
        <TextField
          label="Tên bộ lọc"
          required
          value={name}
          error={nameError}
          onChange={(e) => {
            setName(e.target.value);
            setNameError(null);
          }}
        />
        <label className="flex min-h-9 items-center gap-2 max-md:min-h-11">
          <input
            type="checkbox"
            className={CHECK}
            checked={isDefault}
            onChange={(e) => setIsDefault(e.target.checked)}
          />
          Đặt làm mặc định khi mở màn này
        </label>
        <label className="flex min-h-9 items-start gap-2 max-md:min-h-11">
          <input
            type="checkbox"
            className={`${CHECK} mt-0.5`}
            checked={isShared}
            disabled={!canShare}
            onChange={(e) => setIsShared(e.target.checked)}
          />
          <span>
            Dùng chung cho mọi người
            {!canShare && (
              <span className="block text-caption text-fg-muted">
                <Icon name="forbidden" size={16} className="mr-1 inline" />
                Chỉ quản trị viên lưu được bộ lọc dùng chung.
              </span>
            )}
          </span>
        </label>
        {error && <Alert tone="danger">{error}</Alert>}
      </Dialog>
    </>
  );
}
