// 免費下載（學習單、計畫表）。PDF 由 scripts/downloads/make_downloads.py 產生，放在 public/downloads/。
// posts：要顯示下載框的文章，用檔名結尾那段代碼（例如 h4w8nc2p）對應。
// learn：這份下載對應的線上練習（learn 有更細的分單元練習，主站負責把人帶過去）。

export interface Download {
  id: string;            // 檔名（不含 .pdf），同時是預覽圖檔名
  title: string;
  desc: string;
  pages: number;
  audience: string;      // 給誰用
  group: '社會' | '寒假與開學' | '英文' | '音樂';
  posts: string[];
  learn: { label: string; url: string };
  tool?: { label: string; url: string };
}

export const downloads: Download[] = [
  {
    id: 'continents-oceans-worksheet',
    title: '七大洲五大洋空白地圖＋學習單（附解答）',
    desc: '第 1 頁空白地圖填名稱，第 2 頁面積排序與 12 題問答，第 3 頁解答。',
    pages: 3, audience: '國小社會科、老師與家長', group: '社會',
    posts: ['7p96amfm', 'p6t3w8ja', 'm5d2q7ns'],
    learn: { label: '世界地理 10 題線上測驗', url: 'https://learn.chparenting.com/history-geo/world/world-geography' },
    tool: { label: '七大洲五大洋互動地圖', url: '/tools/continents-oceans/' },
  },
  {
    id: 'winter-break-21-day-plan-2027',
    title: '2027 寒假 21 天學習計畫表＋每日作息表',
    desc: '1/21～2/10 每天一列，做完打勾；第 2 頁是可以貼冰箱的作息表。',
    pages: 2, audience: '國小家長、安親班', group: '寒假與開學',
    posts: ['h4w8nc2p', 'k9b4f6tr', 'w7k2r9pa', 'q4m8t2xe'],
    learn: { label: '國小數學分主題線上練習', url: 'https://learn.chparenting.com/math' },
  },
  {
    id: 'back-to-school-7-day-checklist-2027',
    title: '開學收心 7 天倒數表＋書包檢查表（2027 寒假版）',
    desc: '2/4～2/10 每天一件事，做完打勾；附開學前一晚的書包檢查表。',
    pages: 1, audience: '國小家長', group: '寒假與開學',
    posts: ['r6p2wk9c'],
    learn: { label: '九九乘法線上練習', url: 'https://learn.chparenting.com/math/times-table' },
  },
  {
    id: 'gept-elementary-10-day-sprint-2027-01',
    title: '全民英檢初級 1/9 聽讀：考前 10 天衝刺表',
    desc: '12/30～1/8 每天 30 分鐘的打勾表、模擬成績紀錄、考試當天攜帶清單，另附聽寫單。',
    pages: 2, audience: '考生家長、英文老師', group: '英文',
    posts: ['z3n6p8vd'],
    learn: { label: '初級模擬測驗（線上）', url: 'https://learn.chparenting.com/elementary/mock-test' },
  },
  {
    id: 'english-dictation-sheet-20',
    title: '英文單字聽寫單（20 格，可重複列印）',
    desc: '英文、中文、要重考三欄，一週考一個單元；老師上課、家長在家都能用。',
    pages: 1, audience: '英文老師、安親班、家長', group: '英文',
    posts: ['k2p7wq4e', 'ab1cd2ef', 'cj7np2qs', 'c5n9hd2j'],
    learn: { label: '初級 20 個單元的單字與練習單', url: 'https://learn.chparenting.com/elementary' },
  },
  {
    id: 'music-staff-paper-note-practice',
    title: '空白五線譜＋認音練習單（附解答）',
    desc: '第 1 頁空白五線譜，第 2 頁 32 個音符寫唱名與音名，第 3 頁解答。',
    pages: 3, audience: '音樂老師、學琴的孩子', group: '音樂',
    posts: ['7n2h39t7', 'j1btt4m2'],
    learn: { label: '樂理線上練習', url: 'https://learn.chparenting.com/music' },
  },
];

export const downloadsForPath = (pathname: string): Download[] => {
  let p = pathname;
  try { p = decodeURIComponent(pathname); } catch { /* 保留原字串 */ }
  p = p.replace(/\/$/, '');
  return downloads.filter((d) => d.posts.some((code) => p.endsWith('-' + code)));
};
