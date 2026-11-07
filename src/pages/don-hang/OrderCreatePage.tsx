// BH-05 Tạo đơn hàng thẳng từ cơ hội (khung BH05_tao, R-TIEN-02, R-CRM-16, R-CRM-19): bấm "Tạo đơn hàng" trên bản ghi cơ hội (đang ở L8) mở form
// trắng, CHƯA có mã. Bấm Lưu mới tạo đơn Nháp và cấp mã trong cùng giao dịch (create_order_from_opportunity, máy chủ tính giá, chiết khấu, tổng);
// bấm Huỷ thì bỏ hết, về cơ hội. Lưới dòng dùng lại lưới của Báo giá (ô chọn gói, em, hình thức, số lượng, chiết khấu, xem trước giá do máy chủ tính,
// giao diện KHÔNG tính tiền). Anh chốt 07/11 (Q-67): bỏ "+ Thêm cả nhà" ở giai đoạn này; Mã lớp, Ngày vào lớp chờ phân hệ Đào tạo (lưới Báo giá
// chưa có hai cột này). Điện thoại chỉ đọc (Đ248): không tạo được.
import { useMemo, useState } from 'react';
import { flushSync } from 'react-dom';
import { Link, useNavigate, useSearchParams } from 'react-router';
import { useNavigateFrom } from '../../layout/crumbTrail';
import { useCrumbTail } from '../../layout/CrumbTail';
import { HmtError, errorOf, useDb } from '../../lib/db';
import { useAuth } from '../../lib/auth/authContext';
import { formatDate } from '../../lib/format';
import { useAccess } from '../../nav/AccessContext';
import { DetailField, RecordDetail } from '../../record/Detail';
import { Button } from '../../ui/Button';
import { Tag } from '../../ui/Data';
import { Spinner, StateView } from '../../ui/Feedback';
import { Select } from '../../ui/Overlays';
import type { StageStep } from '../../ui/Stage';
import { NARROW_TABLE, useMedia } from '../../ui/useMedia';
import { useToast } from '../../ui/toastContext';
import {
  blankRow,
  buildSaveLines,
  rowsSignature,
  validateRows,
  type EditRow,
  type RowIssue,
} from '../bao-gia/quoteEdit';
import { QuoteLineEditor } from '../bao-gia/QuoteLineEditor';
import { useOpportunityStudents } from '../bao-gia/useQuoteData';
import { useOpportunity } from '../co-hoi/useOppData';
import { formatPhone } from '../lead/leadFormat';
import { useLeadCatalogs } from '../lead/useCatalogs';
import { createOrderFromOpportunity, useOrderEditOptions, useRefreshOrders } from './useOrderData';

export function OrderCreatePage() {
  const [params] = useSearchParams();
  const opportunityId = params.get('co-hoi') ?? undefined;
  const phone = useMedia(NARROW_TABLE);
  const access = useAccess();
  const query = useOpportunity(opportunityId);
  const back = opportunityId === undefined ? '/crm/co-hoi' : `/crm/co-hoi/${opportunityId}`;
  const backLink = (
    <Link to={back} className="font-medium text-link hover:underline">
      Về cơ hội
    </Link>
  );

  if (opportunityId === undefined)
    return (
      <StateView kind="not-found" title="Chưa chọn cơ hội" actions={backLink}>
        Đơn hàng chỉ tạo từ luồng nghiệp vụ: mở cơ hội ở L8 rồi bấm Tạo đơn hàng.
      </StateView>
    );
  if (phone)
    return (
      <StateView kind="forbidden" title="Tạo đơn hàng chỉ có trên máy tính" actions={backLink}>
        Trên điện thoại đơn hàng chỉ xem được.
      </StateView>
    );
  if (query.isPending) return <Spinner label="Đang tải cơ hội…" />;
  if (query.isError) {
    const forbidden = query.error instanceof HmtError && query.error.code === 'HMT_KHONG_CO_QUYEN';
    return (
      <StateView
        kind={forbidden ? 'forbidden' : 'error'}
        title={forbidden ? 'Bạn không có quyền xem cơ hội này' : 'Không tải được cơ hội'}
        actions={backLink}
      >
        {errorOf(query.error).message}
      </StateView>
    );
  }
  const opp = query.data;
  if (!access.can('SALES_ORDER', 'TAO') || !access.featureOn('BAN_HANG'))
    return (
      <StateView kind="forbidden" title="Bạn chưa lập được đơn hàng ở cơ sở này" actions={backLink}>
        Cần quyền lập đơn hàng và phân hệ Bán hàng đã bật ở cơ sở của cơ hội.
      </StateView>
    );
  if (opp.record_status === 'DA_GOP')
    return (
      <StateView kind="forbidden" title="Cơ hội đã gộp vào bản khác" actions={backLink}>
        Không tạo đơn hàng cho cơ hội đã gộp.
      </StateView>
    );
  if (opp.stage_code !== 'L8')
    return (
      <StateView kind="forbidden" title="Cơ hội chưa ở L8" actions={backLink}>
        Cơ hội cần ở L8 (phụ huynh đã thanh toán) mới tạo được đơn hàng (R-CRM-16).
      </StateView>
    );
  return (
    <CreateForm
      opportunityId={opp.id}
      opportunityCode={opp.code}
      parent={`${opp.parent_name} · ${opp.parent_code} · ${formatPhone(opp.parent_phone)}`}
      branch={`${opp.branch_code} ${opp.branch_name}`}
    />
  );
}

function CreateForm({
  opportunityId,
  opportunityCode,
  parent,
  branch,
}: {
  opportunityId: string;
  opportunityCode: string;
  parent: string;
  branch: string;
}) {
  const navigate = useNavigate();
  const openFrom = useNavigateFrom();
  const supabase = useDb();
  const toast = useToast();
  const { claims } = useAuth();
  const catalogs = useLeadCatalogs();
  const refreshList = useRefreshOrders();
  const students = useOpportunityStudents(opportunityId, true);
  const options = useOrderEditOptions(true);
  useCrumbTail('Tạo đơn hàng');
  const [rows, setRows] = useState<EditRow[]>(() => [blankRow()]);
  const [termId, setTermId] = useState('');
  const [issues, setIssues] = useState<RowIssue[]>([]);
  const [saveError, setSaveError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [seeded, setSeeded] = useState(false);
  const [saved, setSaved] = useState(false);

  // R-TIEN-35: dòng đầu mặc định em đầu của cơ hội (đổi được), đặt một lần khi danh sách em về.
  const firstStudent = students.data?.[0]?.id;
  if (!seeded && firstStudent !== undefined) {
    setSeeded(true);
    setRows((cur) =>
      cur.map((r, i) => (i === 0 && r.studentId === '' ? { ...r, studentId: firstStudent } : r)),
    );
  }

  // Chưa đổi gì ngoài dòng trắng mặc định (kể cả em đầu đặt sẵn) thì Huỷ không hỏi.
  const initialSignature = useMemo(
    () => rowsSignature([{ ...blankRow(), studentId: firstStudent ?? '' }]),
    [firstStudent],
  );
  const dirty = rowsSignature(rows) !== initialSignature || termId !== '';
  const steps: StageStep[] = ['NHAP', 'DA_TRINH', 'DA_DUYET'].map((code) => ({
    code,
    label: catalogs.name('ORDER_STATUS', code) ?? code,
  }));

  async function save() {
    if (saving) return;
    const found = validateRows(rows);
    setIssues(found);
    setSaveError(null);
    if (found.length > 0) return;
    setSaving(true);
    try {
      const created = await createOrderFromOpportunity(
        supabase,
        opportunityId,
        buildSaveLines(rows),
        termId === '' ? null : termId,
      );
      await refreshList();
      toast({ title: `Đã tạo đơn ${created.code}.` });
      // Đã lưu: tắt cảnh báo rời trang (không còn thay đổi chưa lưu) rồi mở bản ghi vừa tạo.
      flushSync(() => setSaved(true));
      void navigate(`/crm/don-hang/${created.id}`, { replace: true });
    } catch (e) {
      // Lỗi nghiệp vụ (HMT_*) hiện thẳng câu tiếng Việt của máy chủ, giữ nguyên bản đang nhập.
      setSaveError(errorOf(e).message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <RecordDetail
      kind="Đơn hàng"
      title="Tạo đơn hàng"
      mode="create"
      dirty={dirty && !saved}
      saving={saving}
      onEdit={() => undefined}
      onSave={() => void save()}
      // Huỷ: bỏ hết, chưa có bản ghi (R-CRM-19); về bản ghi cơ hội.
      onCancel={() => void navigate(`/crm/co-hoi/${opportunityId}`)}
      stageShowCode={false}
      stage={{ steps, current: '', forwardOnly: true, onSelect: () => undefined }}
      stageNote="Stage, Smart button và ghi chú mờ đến khi bấm Lưu."
      smart={[
        { key: 'co-hoi', label: 'Cơ hội', icon: 'recruit', count: 0, onOpen: () => undefined },
        { key: 'phu-huynh', label: 'Phụ huynh', icon: 'user', count: 0, onOpen: () => undefined },
        {
          key: 'phieu-thu',
          label: 'Phiếu thu',
          icon: 'payment',
          count: 0,
          onOpen: () => undefined,
        },
      ]}
      aside={
        <p className="rounded-box border border-border bg-surface p-4 text-fg-muted">
          Ghi chú và hoạt động chỉ có sau khi lưu.
        </p>
      }
    >
      <div className="flex flex-col gap-6">
        <section className="flex min-w-0 flex-col">
          <h3 className="mb-1 flex items-center gap-2 text-caption font-semibold tracking-wide text-fg-muted uppercase">
            Tạo đơn hàng <Tag tone="neutral">Chưa lưu</Tag>
          </h3>
          <div className="grid grid-cols-1 gap-x-8 lg:grid-cols-2">
            <dl className="flex min-w-0 flex-col">
              <DetailField label="Mã đơn" hint="cấp khi Lưu, không sửa" mode="view" value="" />
              <DetailField label="Phụ huynh" mode="view" value={parent} />
              <DetailField
                label="Nguồn"
                mode="view"
                value={
                  <Link
                    to={`/crm/co-hoi/${opportunityId}`}
                    onClick={(e) => {
                      e.preventDefault();
                      openFrom(`/crm/co-hoi/${opportunityId}`);
                    }}
                    className="font-medium text-link hover:underline"
                  >
                    {`Cơ hội ${opportunityCode}`}
                  </Link>
                }
              />
              <DetailField label="Cơ sở vận hành" mode="view" value={branch} />
            </dl>
            <dl className="flex min-w-0 flex-col">
              <DetailField
                label="Kiểu thanh toán"
                mode="edit"
                value=""
                hint="danh mục cấu hình; chọn trước khi trình"
                editor={
                  <Select
                    label="Kiểu thanh toán"
                    value={termId}
                    placeholder="Chọn điều khoản"
                    onChange={setTermId}
                    options={(options.data?.terms ?? []).map((t) => ({
                      value: t.id,
                      label: t.name,
                    }))}
                    className="w-full"
                  />
                }
              />
              <DetailField
                label="Ngày lập"
                mode="view"
                value={formatDate(new Date().toISOString())}
              />
              <DetailField label="Người lập" mode="view" value={claims?.name ?? ''} />
            </dl>
          </div>
        </section>
        <section className="flex min-w-0 flex-col">
          <h3 className="mb-1 text-caption font-semibold tracking-wide text-fg-muted uppercase">
            Dòng đơn
          </h3>
          <QuoteLineEditor
            opportunityId={opportunityId}
            rows={rows}
            onRowsChange={setRows}
            issues={issues}
            onIssuesChange={setIssues}
            saveError={saveError}
            saving={saving}
          />
          <p className="mt-2 text-caption text-fg-muted">
            Mã lớp, Ngày vào lớp để trống chờ phân hệ Đào tạo. Đơn giá, giảm, thành tiền, tổng do hệ
            thống tính. Chưa thấy em? Thêm em ở cơ hội.
          </p>
        </section>
        <p>
          <Button variant="text" onClick={() => void navigate(`/crm/co-hoi/${opportunityId}`)}>
            Về cơ hội
          </Button>
        </p>
      </div>
    </RecordDetail>
  );
}
