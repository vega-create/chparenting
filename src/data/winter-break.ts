// 2027 寒假專區（/winter-break/）的資料。
// posts 用文章檔名結尾的代碼；還沒到上線日的文章，專區頁會自動略過。
// 之後做暑假／開學專區時，複製這個檔與 pages/winter-break/ 改日期和清單即可。

export const WINTER = {
  year: 2027,
  start: '2027-01-21',     // 寒假第一天（四）
  cnyStart: '2027-02-04',  // 春節連假第一天（四）
  end: '2027-02-10',       // 寒假最後一天（三）
  backToSchool: '2027-02-11',
  bannerUntil: '2027-02-15',
};

export interface Stage {
  id: string;
  name: string;
  dates: string;
  from: string;   // 這一段從哪天開始算「現在」
  to: string;
  lead: string;
  posts: string[];
  downloads: string[];
  learn: { label: string; url: string }[];
  tools?: { label: string; url: string }[];
}

export const stages: Stage[] = [
  {
    id: 'before', name: '放假前', dates: '現在～1/20（三）休業式', from: '2026-12-01', to: '2027-01-20',
    lead: '先把日期看清楚，印一張計畫表，和孩子講好寒假每天的固定時段和 3C 怎麼用。',
    posts: ['d8t3w6yn', 'h4w8nc2p', 'w7k2r9pa'],
    downloads: ['winter-break-21-day-plan-2027', 'winter-break-screen-time-agreement-2027'],
    learn: [{ label: '免費學習平台：英檢、日檢、數學、國語、樂理、社會', url: 'https://learn.chparenting.com/' }],
  },
  {
    id: 'first', name: '寒假前兩週', dates: '1/21（四）～2/3（三）', from: '2027-01-21', to: '2027-02-03',
    lead: '真正能安靜讀書的 14 天。每天 40 分鐘，只補上學期最弱的那一兩個單元，寒假作業在這兩週寫完。',
    posts: ['q4m8t2xe', 't5m9b2gx', 'j7d2x8vf', 'i0t4v9'],
    downloads: ['winter-break-life-bingo-2027', 'english-dictation-sheet-20', 'continents-oceans-worksheet'],
    learn: [
      { label: '國小數學分主題練習', url: 'https://learn.chparenting.com/math' },
      { label: '九九乘法練習', url: 'https://learn.chparenting.com/math/times-table' },
      { label: '全民英檢初級 20 個單元', url: 'https://learn.chparenting.com/elementary' },
      { label: '教育桌遊（數獨、記憶、邏輯）', url: 'https://learn.chparenting.com/board-games' },
    ],
  },
  {
    id: 'cny', name: '春節', dates: '2/4（四）～2/10（三）', from: '2027-02-04', to: '2027-02-10',
    lead: '不中斷、不加量：每天 10 題就好。紅包和年節習俗本身就是很好的教材。',
    posts: ['v3j8n2lq', 'lnoqvwx6', 'xsh4l8hb', 'g4x7c2mb'],
    downloads: ['red-envelope-money-record', 'lunar-new-year-worksheet'],
    learn: [
      { label: '零用錢預算練習', url: 'https://learn.chparenting.com/finance/allowance-budget' },
      { label: '台灣節慶與文化', url: 'https://learn.chparenting.com/history-geo/taiwan/taiwan-culture' },
    ],
  },
  {
    id: 'back', name: '開學前', dates: '2/4（四）～2/11（四）開學', from: '2027-02-04', to: '2027-02-11',
    lead: '和春節同一週。前幾天只顧作息，最後三天檢查寒假作業、收書包。',
    posts: ['k9b4f6tr', 'r6p2wk9c', 'n2r8v5yk'],
    downloads: ['winter-homework-7-day-countdown', 'back-to-school-7-day-checklist-2027'],
    learn: [
      { label: '數學應用題練習', url: 'https://learn.chparenting.com/math/word-problems' },
      { label: '成語練習', url: 'https://learn.chparenting.com/chinese-lang/middle/idioms' },
    ],
    tools: [{ label: '待辦事項優先排序', url: '/tools/priority/' }],
  },
];

// 適合老師印給全班的下載
export const teacherDownloads = [
  'winter-break-life-bingo-2027', 'winter-break-21-day-plan-2027', 'winter-homework-7-day-countdown', 'lunar-new-year-worksheet',
  'continents-oceans-worksheet', 'english-dictation-sheet-20', 'music-staff-paper-note-practice',
];

export const winterPostCodes = [...new Set(stages.flatMap((s) => s.posts))];

export const isWinterPost = (pathname: string): boolean => {
  let p = pathname;
  try { p = decodeURIComponent(pathname); } catch { /* 保留原字串 */ }
  p = p.replace(/\/$/, '');
  return winterPostCodes.some((c) => p.endsWith('-' + c));
};
