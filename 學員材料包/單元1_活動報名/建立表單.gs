/**
 * 一鍵建立「單元 1」兩份 Google 表單（練習用，皆為虛構資料）
 * 使用：script.new → 全選取代 → 儲存 → 執行 createWorkshopForms → 看「執行記錄」
 * 會建立：A 研習報名（含連結的回覆試算表）、B 會後回饋
 * 不會收集電子郵件地址的內建選項；不會寄出任何信件。
 */
function createWorkshopForms() {
  // ---------- 表單 A：研習報名 ----------
  var a = FormApp.create('115 學年度 教師 AI 研習報名（練習用）');
  a.setDescription('本表單為課程練習，請勿填寫真實個人資料，姓名與信箱請用虛構的。');
  a.setCollectEmail(false);
  a.setLimitOneResponsePerUser(false);

  a.addTextItem().setTitle('姓名（可用化名）').setRequired(true);
  a.addTextItem().setTitle('服務學校（可用虛構校名）').setRequired(true);

  var emailValidation = FormApp.createTextValidation()
    .requireTextIsEmail()
    .setHelpText('請輸入電子郵件格式，例如 name@example.com')
    .build();
  a.addTextItem()
    .setTitle('電子郵件（練習用，例如 name@example.com）')
    .setValidation(emailValidation)
    .setRequired(true);

  a.addMultipleChoiceItem().setTitle('職務')
    .setChoiceValues(['導師', '科任教師', '行政教師', '主任', '代理教師'])
    .setRequired(true);
  a.addMultipleChoiceItem().setTitle('餐點')
    .setChoiceValues(['葷食', '素食', '不用餐'])
    .setRequired(true);
  a.addMultipleChoiceItem().setTitle('是否需要接駁')
    .setChoiceValues(['是', '否'])
    .setRequired(true);
  a.addParagraphTextItem().setTitle('想問講師的問題').setRequired(false);

  // 建立並連結回覆試算表
  var ss = SpreadsheetApp.create('研習報名回覆（表單連結）');
  a.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());

  // ---------- 表單 B：會後回饋 ----------
  var b = FormApp.create('教師 AI 研習 會後回饋（練習用）');
  b.setDescription('本表單為課程練習，請勿填寫真實個人資料。');
  b.setCollectEmail(false);

  b.addScaleItem().setTitle('整體滿意度')
    .setBounds(1, 5).setLabels('不滿意', '非常滿意').setRequired(true);
  b.addCheckboxItem().setTitle('最有收穫的部分')
    .setChoiceValues(['報到與開場', '主題一：Gemini 入門與提示詞', '主題二：Workspace 工具串接', '分組演練與抓錯'])
    .setRequired(false);
  b.addTextItem().setTitle('回去後最想先用的功能').setRequired(false);
  b.addParagraphTextItem().setTitle('建議與想補充的').setRequired(false);

  // ---------- 輸出連結 ----------
  var copyA = a.getEditUrl().replace(/\/edit.*$/, '/copy');
  var copyB = b.getEditUrl().replace(/\/edit.*$/, '/copy');
  Logger.log('【A 報名表】編輯：' + a.getEditUrl());
  Logger.log('【A 報名表】填寫：' + a.getPublishedUrl());
  Logger.log('【A 報名表】建立副本：' + copyA);
  Logger.log('【A 回覆試算表】' + ss.getUrl());
  Logger.log('【B 回饋表】編輯：' + b.getEditUrl());
  Logger.log('【B 回饋表】填寫：' + b.getPublishedUrl());
  Logger.log('【B 回饋表】建立副本：' + copyB);
}
