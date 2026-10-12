// Trang mẫu thành phần: nơi xem và kiểm các khuôn chưa có màn thật dùng tới ở giai đoạn 0
// (thanh trạng thái, nút liên kết, hộp thoại chặn, ô chọn có tìm, khoảng ngày, ô tiền, đính kèm,
// cảnh báo rời trang). Toàn bộ dữ liệu ở đây là dữ liệu giả, không đọc ghi cơ sở dữ liệu.
import { useState } from 'react';
import { Button } from '../../ui/Button';
import { BlockingDialog, UnsavedGuard } from '../../ui/Dialogs';
import { Alert } from '../../ui/Feedback';
import { TextField } from '../../ui/Field';
import type { DateRangeValue } from '../../ui/datePresets';
import { FilterBar } from '../../ui/FilterBar';
import type { QuickValue } from '../../ui/filterLogic';
import { Combobox, DateRange, FileUpload, MoneyInput } from '../../ui/Inputs';
import { Card, PageHeader, SmartButtonGroup, StatusBar, type Step } from '../../ui/Record';
import { useToast } from '../../ui/toastContext';

// Dữ liệu giả theo ví dụ của gói thiết kế. Ở màn thật, tên bước và danh mục đọc từ cơ sở dữ liệu.
const STEPS: Step[] = [
  { code: 'L1', label: 'L1 Mới' },
  { code: 'L2', label: 'L2 Đã liên hệ' },
  { code: 'L3', label: 'L3 Quan tâm' },
  { code: 'L4', label: 'L4 Khách hàng tiềm năng' },
  { code: 'L5', label: 'L5 Đặt lịch kiểm tra' },
  { code: 'L6', label: 'L6 Đã kiểm tra' },
  { code: 'L7', label: 'L7 Đã báo giá' },
  { code: 'L8', label: 'L8 Chốt' },
];
const CLASSES = [
  { value: '8a1', label: '8A1 Đại', hint: 'CS1 · 13/15 em', keywords: 'LOP-CS1-0001' },
  { value: '9a2', label: '9A2 Đại', hint: 'CS1 · 12/15 em', keywords: 'LOP-CS1-0002' },
  { value: '7a1', label: '7A1 Hình', hint: 'CS5 · 15/15 em', disabledReason: 'Hết chỗ' },
  { value: '6b1', label: '6B1 Số học', hint: 'CS5 · 9/15 em', keywords: 'LOP-CS5-0004' },
];
const QUICK = [
  {
    key: 'mine',
    label: 'Của tôi',
    options: [
      { value: 'sale', label: 'Tôi là sale' },
      { value: 'grader', label: 'Tôi là giáo viên chấm' },
    ],
  },
  {
    key: 'time',
    label: 'Thời gian',
    options: [
      { value: 'late', label: 'Quá hạn' },
      { value: 'today', label: 'Hôm nay' },
      { value: 'soon', label: 'Sắp tới' },
      { value: 'none', label: 'Chưa có lịch' },
    ],
  },
];
const DEMO_DEPOSIT = 500_000; // allow-number: số tiền giả để minh hoạ ô nhập tiền
const DEMO_PRICE = 220_000; // allow-number: số tiền giả để minh hoạ ô "hệ thống tính"

export function PatternGalleryPage() {
  const toast = useToast();
  const [step, setStep] = useState('L4');
  const [blocked, setBlocked] = useState(false);
  const [one, setOne] = useState<string[]>([]);
  const [many, setMany] = useState<string[]>(['8a1']);
  const [range, setRange] = useState<DateRangeValue>(null);
  const [money, setMoney] = useState<number | null>(DEMO_DEPOSIT);
  const [quick, setQuick] = useState<QuickValue>({ mine: ['sale'], time: ['late', 'today'] });
  const [search, setSearch] = useState('');
  const [draft, setDraft] = useState('');

  return (
    <div className="flex flex-col gap-4">
      <PageHeader
        title="Trang mẫu thành phần"
        meta="Dữ liệu giả, không lưu. Dùng để xem và kiểm các khuôn chưa có màn thật."
        links={
          <SmartButtonGroup
            links={[
              { label: 'Phiếu thu', count: 2, to: '#', icon: 'sales' },
              { label: 'Ghi danh', count: 3, to: '#', icon: 'training' },
              { label: 'Đơn hàng', count: 1, to: '#' },
              { label: 'Ticket', count: 0, to: '#' },
              { label: 'Kiểm tra', count: 1, to: '#' },
              { label: 'Tái tục', count: 1, to: '#' },
            ]}
          />
        }
      />

      <section aria-labelledby="mau-trang-thai" className="flex flex-col gap-2">
        <h2 id="mau-trang-thai" className="text-h3">
          Thanh trạng thái và hộp thoại chặn
        </h2>
        <StatusBar
          steps={STEPS}
          current={step}
          actions={
            <>
              <Button variant="primary" onClick={() => setBlocked(true)}>
                Chuyển L5
              </Button>
              <Button
                onClick={() =>
                  toast({
                    title: 'Đã ghi nhận cuộc gọi',
                    action: { label: 'Hoàn tác', onClick: () => undefined },
                  })
                }
              >
                Ghi cuộc gọi
              </Button>
            </>
          }
          onStepClick={(next) => {
            // Luật mẫu (R-CRM-02, R-CRM-03): chỉ đi tới; sang L5 cần đủ tên và năm sinh học sinh.
            if (next.code === 'L5') setBlocked(true);
            else setStep(next.code);
          }}
        />
        <StatusBar
          steps={[
            { code: 'NHAP', label: 'Nháp' },
            { code: 'DA_TRINH', label: 'Đã trình' },
            { code: 'DA_DUYET', label: 'Đã duyệt' },
          ]}
          current="DA_TRINH"
          terminal={{ label: 'Từ chối', tone: 'danger' }}
          locked="Đã khoá sổ"
        />
        <BlockingDialog
          open={blocked}
          onOpenChange={setBlocked}
          title="Chưa chuyển sang L5 được"
          description="Cơ hội cần đủ thông tin học sinh trước khi đặt lịch kiểm tra."
          reasons={[
            { text: 'Thiếu tên học sinh', onGo: () => undefined, goLabel: 'Đến ô này' },
            { text: 'Thiếu năm sinh học sinh', onGo: () => undefined, goLabel: 'Đến ô này' },
          ]}
        />
      </section>

      <section aria-labelledby="mau-loc" className="flex flex-col gap-2">
        <h2 id="mau-loc" className="text-h3">
          Lọc nhanh (trong nhóm là HOẶC, khác nhóm là VÀ)
        </h2>
        <FilterBar
          searchLabel="Tìm theo tên, số điện thoại, mã"
          search={search}
          onSearchChange={setSearch}
          quickGroups={QUICK}
          quick={quick}
          onQuickChange={setQuick}
          resultCount={0}
          activeCount={Object.values(quick).flat().length}
          onClear={() => setQuick({})}
          filters={<DateRange label="Khoảng ngày" value={range} onChange={setRange} />}
        />
      </section>

      <section aria-labelledby="mau-nhap" className="flex flex-col gap-2">
        <h2 id="mau-nhap" className="text-h3">
          Ô nhập của biểu mẫu
        </h2>
        <Card className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <Combobox
            label="Lớp"
            options={CLASSES}
            value={one}
            onChange={setOne}
            placeholder="Chọn lớp"
            required
            help="Gõ tên hoặc mã lớp, không cần dấu."
          />
          <Combobox
            label="Lớp (chọn nhiều)"
            options={CLASSES}
            value={many}
            onChange={setMany}
            multiple
          />
          <MoneyInput
            label="Tiền cọc"
            value={money}
            onChange={setMoney}
            required
            error={money === null ? 'Hãy nhập số tiền cọc.' : null}
          />
          <MoneyInput label="Đơn giá một giờ" value={DEMO_PRICE} readOnly />
          <TextField
            label="Ghi chú (thử cảnh báo rời trang)"
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            help="Gõ vài chữ rồi bấm sang mục khác ở menu: hệ thống hỏi trước khi rời trang."
          />
          <FileUpload label="Tải chứng từ lên" available={false} />
        </Card>
        {draft !== '' && <Alert tone="warning">Có thay đổi chưa lưu trên trang này.</Alert>}
        <UnsavedGuard when={draft !== ''} />
      </section>
    </div>
  );
}
