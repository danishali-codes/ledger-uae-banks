"""Original illustrative formats, not observed wording from real banks.

Four independently authored patterns per language/scenario. Indices 0/1 train,
2 validation, 3 challenge. Mixed variants share their English family's split.
"""
CATALOG={
 'standing_order':([
  'Standing order scheduled: {due_currency} {due_amount} to {counterparty} on {due_date}. No funds sent yet.',
  'Your recurring transfer to {counterparty} is scheduled for {due_date}. Next amount {due_amount} {due_currency}.',
  'Future payment instruction: beneficiary {counterparty}, {due_currency}{due_amount}, execution date {due_date}. This is not a debit receipt.',
  'Standing instruction notice | next transfer {due_amount} {due_currency} | {counterparty} | planned date {due_date}.'
 ],[
  'أمر دفع دائم مجدول: {due_amount} {due_currency} إلى {counterparty} بتاريخ {due_date}. لم ترسل الأموال بعد.',
  'تحويلك الدوري إلى {counterparty} مجدول بتاريخ {due_date}. الدفعة القادمة {due_currency} {due_amount}.',
  'تعليمات دفع مستقبلية: المستفيد {counterparty}، المبلغ {due_amount} {due_currency}، التنفيذ {due_date}. ليست رسالة خصم.',
  'إشعار أمر دائم / التحويل القادم {due_currency}{due_amount} / {counterparty} / التاريخ المخطط {due_date}.'
 ]),
 'purchase':([
  'Card purchase: {transaction_currency} {transaction_amount} at {merchant}. Card **{card_last4}. Outcome: @status.',
  'Merchant {merchant}; card {card_last4}; purchase amount {transaction_amount} {transaction_currency}. @status. Available {balance_currency} {balance_amount}.',
  '@status purchase on {transaction_date} at {transaction_time}: {merchant}, {transaction_currency}{transaction_amount}. Reference {reference}.',
  'POS activity | **{card_last4} | {merchant} | {transaction_amount} {transaction_currency} | @status | remaining {balance_currency} {balance_amount}.'
 ],[
  'شراء بالبطاقة المنتهية {card_last4} لدى {merchant} بمبلغ {transaction_amount} {transaction_currency}. الحالة: @status.',
  'التاجر {merchant}، قيمة الشراء {transaction_currency} {transaction_amount}، الرصيد {balance_currency} {balance_amount}. @status.',
  'عملية شراء بتاريخ {transaction_date} الساعة {transaction_time} لدى {merchant}: {transaction_amount} {transaction_currency}. @status. المرجع {reference}.',
  'نقطة بيع / {merchant} / بطاقة {card_last4} / {transaction_currency}{transaction_amount} / @status / المتاح {balance_amount} {balance_currency}.'
 ]),
 'transfer_out':([
  'Transfer to {counterparty}: {transaction_currency} {transaction_amount}. @status. Account **{account_last4}. Ref {reference}.',
  '@status outgoing funds transfer of {transaction_amount} {transaction_currency} to {counterparty}. Fee {fee_currency} {fee_amount}.',
  'Remittance sent to {counterparty}; amount {transaction_currency} {transaction_amount}; date {transaction_date}; time {transaction_time}; @status.',
  'Beneficiary: {counterparty}. Outbound transfer: {transaction_amount} {transaction_currency}. Processing result: @status. Remaining {balance_currency} {balance_amount}.'
 ],[
  'حوالة صادرة إلى {counterparty} بقيمة {transaction_amount} {transaction_currency}. @status. الحساب {account_last4}. المرجع {reference}.',
  'تحويل إلى {counterparty}: {transaction_currency} {transaction_amount}. الرسوم {fee_amount} {fee_currency}. الحالة @status.',
  'تم إرسال حوالة إلى {counterparty} بتاريخ {transaction_date} الساعة {transaction_time} بمبلغ {transaction_amount} {transaction_currency}. @status.',
  'المستفيد {counterparty}؛ تحويل صادر {transaction_currency}{transaction_amount}؛ نتيجة المعالجة @status؛ الرصيد {balance_amount} {balance_currency}.'
 ]),
 'transfer_in':([
  'Incoming transfer from {counterparty}: {transaction_currency} {transaction_amount}. @status. Ref {reference}.',
  '{counterparty} sent {transaction_amount} {transaction_currency} to account **{account_last4}. Incoming transfer @status.',
  'Funds received from {counterparty} on {transaction_date} at {transaction_time}: {transaction_currency} {transaction_amount}. @status.',
  'Inbound remittance / sender {counterparty} / {transaction_amount} {transaction_currency} / @status / balance {balance_currency} {balance_amount}.'
 ],[
  'حوالة واردة من {counterparty} بقيمة {transaction_amount} {transaction_currency}. @status. المرجع {reference}.',
  'أرسل {counterparty} مبلغ {transaction_currency} {transaction_amount} إلى الحساب {account_last4}. التحويل الوارد @status.',
  'استلام أموال من {counterparty} بتاريخ {transaction_date} الساعة {transaction_time} بمبلغ {transaction_amount} {transaction_currency}. @status.',
  'تحويل وارد / المرسل {counterparty} / {transaction_currency}{transaction_amount} / @status / الرصيد {balance_amount} {balance_currency}.'
 ]),
 'cash_withdrawal':([
  'ATM cash withdrawal of {transaction_currency} {transaction_amount}. Card **{card_last4}. @status.',
  'Cash taken from ATM using account {account_last4}: {transaction_amount} {transaction_currency}. @status. Balance {balance_currency} {balance_amount}.',
  '@status cash withdrawal on {transaction_date}, {transaction_time}. Amount {transaction_currency} {transaction_amount}; ref {reference}.',
  'ATM operation: withdrawal. Card {card_last4}. Result @status. Value {transaction_amount} {transaction_currency}. Charge {fee_currency} {fee_amount}.'
 ],[
  'سحب نقدي من الصراف بقيمة {transaction_amount} {transaction_currency}. البطاقة {card_last4}. @status.',
  'سحب من الحساب {account_last4} عبر الصراف: {transaction_currency} {transaction_amount}. @status. الرصيد {balance_amount} {balance_currency}.',
  'عملية سحب نقدي بتاريخ {transaction_date} الساعة {transaction_time}: {transaction_amount} {transaction_currency}. @status. المرجع {reference}.',
  'الصراف الآلي: سحب. البطاقة {card_last4}. النتيجة @status. المبلغ {transaction_currency}{transaction_amount}. الرسوم {fee_amount} {fee_currency}.'
 ]),
 'cash_deposit':([
  'Cash deposit: {transaction_currency} {transaction_amount} into account **{account_last4}. @status.',
  '@status cash deposit of {transaction_amount} {transaction_currency}. Available balance {balance_currency} {balance_amount}.',
  'Cash accepted for account {account_last4} on {transaction_date} at {transaction_time}: {transaction_currency} {transaction_amount}. @status.',
  'CDM receipt | deposit | {transaction_amount} {transaction_currency} | @status | ref {reference}.'
 ],[
  'إيداع نقدي بقيمة {transaction_amount} {transaction_currency} في الحساب {account_last4}. @status.',
  'إيداع نقدي {transaction_currency} {transaction_amount}؛ الحالة @status؛ الرصيد المتاح {balance_amount} {balance_currency}.',
  'استلام إيداع نقدي للحساب {account_last4} بتاريخ {transaction_date} الساعة {transaction_time}: {transaction_amount} {transaction_currency}. @status.',
  'إيصال جهاز الإيداع / إيداع / {transaction_currency}{transaction_amount} / @status / المرجع {reference}.'
 ]),
 'salary':([
  'Salary credit of {transaction_currency} {transaction_amount} from {counterparty}. Account {account_last4}. @status.',
  'Payroll received: {transaction_amount} {transaction_currency}. Employer {counterparty}. @status. Balance {balance_currency} {balance_amount}.',
  'Salary from {counterparty} credited on {transaction_date} at {transaction_time}: {transaction_currency} {transaction_amount}. @status.',
  'Wages payment / employer {counterparty} / amount {transaction_amount} {transaction_currency} / @status / ref {reference}.'
 ],[
  'إيداع راتب بقيمة {transaction_amount} {transaction_currency} من {counterparty}. الحساب {account_last4}. @status.',
  'استلام الراتب: {transaction_currency} {transaction_amount} من جهة العمل {counterparty}. @status. الرصيد {balance_amount} {balance_currency}.',
  'قيد راتب من {counterparty} بتاريخ {transaction_date} الساعة {transaction_time}: {transaction_amount} {transaction_currency}. @status.',
  'دفعة أجور / جهة العمل {counterparty} / {transaction_currency}{transaction_amount} / @status / المرجع {reference}.'
 ]),
 'bill_payment':([
  'Bill payment to {merchant}: {transaction_currency} {transaction_amount}. @status. Account {account_last4}.',
  'Utility bill payment for {merchant}, {transaction_amount} {transaction_currency}. Result @status. Balance {balance_currency} {balance_amount}.',
  '@status bill settlement to {merchant} on {transaction_date} at {transaction_time}. Amount {transaction_currency} {transaction_amount}.',
  'Biller {merchant} | payment {transaction_amount} {transaction_currency} | @status | receipt {reference}.'
 ],[
  'سداد فاتورة إلى {merchant} بمبلغ {transaction_amount} {transaction_currency}. @status. الحساب {account_last4}.',
  'دفع فاتورة خدمات {merchant}: {transaction_currency} {transaction_amount}. النتيجة @status. الرصيد {balance_amount} {balance_currency}.',
  'تسوية فاتورة {merchant} بتاريخ {transaction_date} الساعة {transaction_time}: {transaction_amount} {transaction_currency}. @status.',
  'المفوتر {merchant} / دفعة {transaction_currency}{transaction_amount} / @status / الإيصال {reference}.'
 ]),
 'refund':([
  'Refund from {merchant}: {transaction_currency} {transaction_amount} credited to card {card_last4}. @status.',
  'Merchant {merchant} returned {transaction_amount} {transaction_currency}. Refund @status. Available {balance_currency} {balance_amount}.',
  'Refund credit dated {transaction_date}, {transaction_time}: {transaction_currency} {transaction_amount} from {merchant}. @status.',
  'Credit advice / merchant refund / {merchant} / {transaction_amount} {transaction_currency} / @status / ref {reference}.'
 ],[
  'استرداد من {merchant} بقيمة {transaction_amount} {transaction_currency} إلى البطاقة {card_last4}. @status.',
  'أعاد التاجر {merchant} مبلغ {transaction_currency} {transaction_amount}. الاسترداد @status. المتاح {balance_amount} {balance_currency}.',
  'قيد استرداد بتاريخ {transaction_date} الساعة {transaction_time}: {transaction_amount} {transaction_currency} من {merchant}. @status.',
  'إشعار دائن / استرداد تاجر / {merchant} / {transaction_currency}{transaction_amount} / @status / المرجع {reference}.'
 ]),
 'reversal':([
  'Purchase reversal: {transaction_currency} {transaction_amount} returned from {merchant}. Card {card_last4}. @status.',
  'Original debit at {merchant} reversed; credit {transaction_amount} {transaction_currency}. @status. Balance {balance_currency} {balance_amount}.',
  'Reversal of card purchase from {merchant} on {transaction_date} at {transaction_time}: {transaction_currency} {transaction_amount}. @status.',
  'Adjustment advice: purchase cancelled and funds restored. {merchant}; {transaction_amount} {transaction_currency}; ref {reference}; @status.'
 ],[
  'عكس عملية شراء: إعادة {transaction_amount} {transaction_currency} من {merchant}. البطاقة {card_last4}. @status.',
  'عكس الخصم الأصلي لدى {merchant} وإعادة {transaction_currency} {transaction_amount}. @status. الرصيد {balance_amount} {balance_currency}.',
  'عكس شراء بالبطاقة لدى {merchant} بتاريخ {transaction_date} الساعة {transaction_time}: {transaction_amount} {transaction_currency}. @status.',
  'تعديل: إلغاء الشراء وإعادة الأموال. {merchant}؛ {transaction_currency}{transaction_amount}؛ المرجع {reference}؛ @status.'
 ]),
 'fee':([
  'Account maintenance fee debited: {transaction_currency} {transaction_amount}. Account {account_last4}. @status.',
  'Service charge {transaction_amount} {transaction_currency}. @status. Available balance {balance_currency} {balance_amount}.',
  'Bank fee charged on {transaction_date} at {transaction_time}: {transaction_currency} {transaction_amount}. Reference {reference}. @status.',
  'Debit advice | service fee | {transaction_amount} {transaction_currency} | account {account_last4} | @status.'
 ],[
  'خصم رسوم صيانة الحساب: {transaction_amount} {transaction_currency}. الحساب {account_last4}. @status.',
  'رسوم خدمة {transaction_currency} {transaction_amount}. @status. الرصيد المتاح {balance_amount} {balance_currency}.',
  'رسوم مصرفية بتاريخ {transaction_date} الساعة {transaction_time}: {transaction_amount} {transaction_currency}. المرجع {reference}. @status.',
  'إشعار خصم / رسوم خدمة / {transaction_currency}{transaction_amount} / الحساب {account_last4} / @status.'
 ]),
 'interest':([
  'Interest credited: {transaction_currency} {transaction_amount}. Account {account_last4}. @status.',
  'Savings profit received, {transaction_amount} {transaction_currency}. @status. Balance {balance_currency} {balance_amount}.',
  'Interest credit on {transaction_date} at {transaction_time}: {transaction_currency} {transaction_amount}. @status.',
  'Account profit advice | credit {transaction_amount} {transaction_currency} | ref {reference} | @status.'
 ],[
  'قيد عائد بقيمة {transaction_amount} {transaction_currency}. الحساب {account_last4}. @status.',
  'استلام أرباح الادخار {transaction_currency} {transaction_amount}. @status. الرصيد {balance_amount} {balance_currency}.',
  'قيد أرباح بتاريخ {transaction_date} الساعة {transaction_time}: {transaction_amount} {transaction_currency}. @status.',
  'إشعار عائد الحساب / إيداع {transaction_currency}{transaction_amount} / المرجع {reference} / @status.'
 ]),
 'card_payment':([
  'Credit card payment received: {transaction_currency} {transaction_amount}. Card **{card_last4}. @status.',
  'Payment toward card {card_last4}: {transaction_amount} {transaction_currency}. @status. Available credit {balance_currency} {balance_amount}.',
  'Card repayment booked on {transaction_date} at {transaction_time}: {transaction_currency} {transaction_amount}. @status.',
  'Payment acknowledgement / credit card {card_last4} / {transaction_amount} {transaction_currency} / @status / ref {reference}.'
 ],[
  'استلام سداد بطاقة ائتمان: {transaction_amount} {transaction_currency}. البطاقة {card_last4}. @status.',
  'دفعة لسداد البطاقة {card_last4}: {transaction_currency} {transaction_amount}. @status. الائتمان المتاح {balance_amount} {balance_currency}.',
  'قيد سداد بطاقة بتاريخ {transaction_date} الساعة {transaction_time}: {transaction_amount} {transaction_currency}. @status.',
  'إقرار استلام دفعة / بطاقة ائتمان {card_last4} / {transaction_currency}{transaction_amount} / @status / المرجع {reference}.'
 ]),
 'otp':([
  'OTP {otp_code} to authorize {requested_currency} {requested_amount} at {merchant}. Card {card_last4}. No payment confirmation.',
  'Use {otp_code} to approve the payment request from {merchant} for {requested_amount} {requested_currency}. Do not share the code.',
  'Verification code: {otp_code}. Requested purchase {requested_currency}{requested_amount}, merchant {merchant}. This is not a debit receipt.',
  'Authentication required | code {otp_code} | card {card_last4} | {merchant} | requested {requested_amount} {requested_currency}.'
 ],[
  'رمز التحقق {otp_code} لتفويض {requested_amount} {requested_currency} لدى {merchant}. البطاقة {card_last4}. ليست رسالة تأكيد دفع.',
  'استخدم {otp_code} للموافقة على طلب دفع من {merchant} بقيمة {requested_currency} {requested_amount}. لا تشارك الرمز.',
  'رمز التحقق: {otp_code}. شراء مطلوب {requested_amount} {requested_currency} لدى {merchant}. هذا ليس إيصال خصم.',
  'مطلوب توثيق / الرمز {otp_code} / البطاقة {card_last4} / {merchant} / المطلوب {requested_currency}{requested_amount}.'
 ]),
 'offer':([
  'Special offer at {merchant}: save {discount_percent}% on your next order. Not a transaction alert.',
  'Spend {offer_currency} {offer_amount} at {merchant} to qualify for a reward. Offer only; nothing has been charged.',
  'Promotion: {discount_percent}% discount from {merchant}. Terms apply. No purchase recorded.',
  'Deal reminder | {merchant} | minimum spend {offer_amount} {offer_currency} | promotional message.'
 ],[
  'عرض خاص لدى {merchant}: وفر {discount_percent}% على طلبك القادم. ليست رسالة معاملة.',
  'أنفق {offer_amount} {offer_currency} لدى {merchant} للحصول على مكافأة. عرض فقط ولم يتم الخصم.',
  'إعلان: خصم {discount_percent}% من {merchant}. تطبق الشروط. لم تسجل عملية شراء.',
  'تذكير بعرض / {merchant} / الحد الأدنى للشراء {offer_currency}{offer_amount} / رسالة ترويجية.'
 ]),
 'statement':([
  'Your card {card_last4} statement is ready. Statement balance {balance_currency} {balance_amount}; due date {due_date}.',
  'Monthly account statement for **{account_last4} is available in the app. Closing balance {balance_amount} {balance_currency}.',
  'Statement issued: card {card_last4}. Amount due {due_amount} {due_currency} by {due_date}. This is not a new charge.',
  'Document notification / monthly statement / account {account_last4} / closing {balance_currency}{balance_amount}.'
 ],[
  'كشف البطاقة {card_last4} جاهز. رصيد الكشف {balance_amount} {balance_currency}، تاريخ الاستحقاق {due_date}.',
  'كشف الحساب الشهري للحساب {account_last4} متاح في التطبيق. الرصيد الختامي {balance_currency} {balance_amount}.',
  'إصدار كشف للبطاقة {card_last4}. المستحق {due_currency} {due_amount} بتاريخ {due_date}. ليست رسوم جديدة.',
  'إشعار مستند / كشف شهري / الحساب {account_last4} / الرصيد الختامي {balance_amount} {balance_currency}.'
 ]),
 'payment_due':([
  'Reminder: {due_currency} {due_amount} is due on {due_date} for card {card_last4}. No payment processed.',
  'Please pay {due_amount} {due_currency} by {due_date}. This is a payment reminder, not a debit.',
  'Upcoming bill for {merchant}: {due_currency}{due_amount}. Due {due_date}. Automatic payment has not run yet.',
  'Due notice | card {card_last4} | {due_amount} {due_currency} | deadline {due_date} | awaiting payment.'
 ],[
  'تذكير: المستحق {due_amount} {due_currency} بتاريخ {due_date} للبطاقة {card_last4}. لم تتم معالجة دفع.',
  'يرجى سداد {due_currency} {due_amount} قبل {due_date}. هذا تذكير وليس خصما.',
  'فاتورة قادمة من {merchant}: {due_amount} {due_currency}. الاستحقاق {due_date}. لم ينفذ الدفع التلقائي بعد.',
  'إشعار استحقاق / البطاقة {card_last4} / {due_currency}{due_amount} / الموعد {due_date} / بانتظار السداد.'
 ]),
 'balance':([
  'Balance enquiry: account {account_last4}, available {balance_currency} {balance_amount}. No transaction made.',
  'Your current account balance is {balance_amount} {balance_currency}. Account **{account_last4}.',
  'Requested balance information: {balance_currency}{balance_amount}. This is not a credit or debit.',
  'Account snapshot / **{account_last4} / available funds {balance_amount} {balance_currency}.'
 ],[
  'استعلام رصيد: الحساب {account_last4}، المتاح {balance_amount} {balance_currency}. لم تجر معاملة.',
  'رصيد حسابك الحالي {balance_currency} {balance_amount}. الحساب {account_last4}.',
  'معلومات الرصيد المطلوبة: {balance_amount} {balance_currency}. ليست إيداعا أو خصما.',
  'ملخص الحساب / {account_last4} / الأموال المتاحة {balance_currency}{balance_amount}.'
 ]),
 'security_alert':([
  'Security alert: a new device signed in to your banking profile. If unexpected, open the official app.',
  'Your banking password was changed. Contact support through the app if you did not request this.',
  'New beneficiary added to account {account_last4}. This notice does not confirm a funds transfer.',
  'Access warning | unfamiliar sign-in detected | review your banking security settings.'
 ],[
  'تنبيه أمني: تسجيل دخول من جهاز جديد إلى ملفك المصرفي. إذا لم تتوقع ذلك فافتح التطبيق الرسمي.',
  'تم تغيير كلمة المرور المصرفية. تواصل مع الدعم عبر التطبيق إذا لم تطلب ذلك.',
  'إضافة مستفيد جديد للحساب {account_last4}. هذا الإشعار لا يؤكد تحويل أموال.',
  'تحذير وصول / رصد دخول غير مألوف / راجع إعدادات الأمان المصرفية.'
 ]),
 'account_notice':([
  'Your account {account_last4} contact preferences were updated. No funds moved.',
  'Scheduled banking maintenance tonight. Card and transfer services may be temporarily unavailable.',
  'Please update your identification documents in the app. Account notice only.',
  'Service information | replacement card {card_last4} is ready for collection | no payment required.'
 ],[
  'تم تحديث تفضيلات التواصل للحساب {account_last4}. لم تتحرك أموال.',
  'صيانة مصرفية مجدولة الليلة. قد تتوقف خدمات البطاقات والتحويل مؤقتا.',
  'يرجى تحديث وثائق الهوية عبر التطبيق. إشعار حساب فقط.',
  'معلومات خدمة / البطاقة البديلة {card_last4} جاهزة للاستلام / لا يلزم دفع.'
 ]),
 'delivery':([
  'Your order {order_id} from {merchant} is out for delivery. Tracking {tracking_id}.',
  'Delivery update: package {tracking_id} has arrived. Order {order_id}. No new charge.',
  'Courier notification for order {order_id}: parcel handed to the delivery driver.',
  'Shipment status | {tracking_id} | delivery rescheduled | order {order_id}.'
 ],[
  'طلبك {order_id} من {merchant} خرج للتوصيل. رقم التتبع {tracking_id}.',
  'تحديث توصيل: وصلت الشحنة {tracking_id}. الطلب {order_id}. لا توجد رسوم جديدة.',
  'إشعار توصيل للطلب {order_id}: تم تسليم الطرد إلى السائق.',
  'حالة الشحنة / {tracking_id} / إعادة جدولة التوصيل / الطلب {order_id}.'
 ]),
 'appointment':([
  'Appointment confirmed for {appointment_date} at {appointment_time}. Please arrive ten minutes early.',
  'Reminder of your appointment on {appointment_date}, {appointment_time}. This message is not a payment receipt.',
  'Booking reference {reference}: appointment moved to {appointment_date} at {appointment_time}.',
  'Visit schedule | date {appointment_date} | time {appointment_time} | confirmation {reference}.'
 ],[
  'تم تأكيد الموعد بتاريخ {appointment_date} الساعة {appointment_time}. يرجى الحضور مبكرا.',
  'تذكير بموعدك بتاريخ {appointment_date} الساعة {appointment_time}. هذه ليست رسالة دفع.',
  'مرجع الحجز {reference}: نقل الموعد إلى {appointment_date} الساعة {appointment_time}.',
  'جدول الزيارة / التاريخ {appointment_date} / الوقت {appointment_time} / التأكيد {reference}.'
 ]),
 'personal':([
  'Can you transfer {requested_currency} {requested_amount} later? This is a personal request, not a bank receipt.',
  'I paid for dinner yesterday. Please remind me to send you the receipt.',
  'Did you get the bank message? Let us talk after work.',
  'Please bring cash for the trip. I have not made a transfer.'
 ],[
  'هل يمكنك تحويل {requested_amount} {requested_currency} لاحقا؟ هذا طلب شخصي وليس إيصال بنك.',
  'دفعت ثمن العشاء أمس. ذكرني بإرسال الإيصال لك.',
  'هل وصلتك رسالة البنك؟ لنتحدث بعد العمل.',
  'يرجى إحضار نقود للرحلة. لم أجر تحويلا.'
 ]),
 'unknown':([
  'Account {account_last4} debited {transaction_currency} {transaction_amount}. Reference {reference}.',
  'Adjustment for account {account_last4}: {transaction_amount} {transaction_currency}. Details not supplied.',
  'Financial activity noted: {transaction_currency}{transaction_amount}. Ref {reference}. Transaction type unavailable.',
  'Unrecognized message content. Code {reference}. Further details are not available.'
 ],[
  'خصم من الحساب {account_last4} بقيمة {transaction_amount} {transaction_currency}. المرجع {reference}.',
  'تعديل للحساب {account_last4}: {transaction_currency} {transaction_amount}. لم تذكر التفاصيل.',
  'نشاط مالي مسجل: {transaction_amount} {transaction_currency}. المرجع {reference}. نوع العملية غير متاح.',
  'محتوى رسالة غير معروف. الرمز {reference}. لا تتوفر تفاصيل إضافية.'
 ])
}

def families(split):
    indices={'train':(0,1),'validation':(2,),'challenge':(3,)}[split]
    return [(scenario,language,index) for scenario in CATALOG for language in ('en','ar','mixed') for index in indices]

def family_id(scenario,language,index):
    # English and mixed share a family: a bilingual prefix is not a new format.
    return f'{scenario}.{"ar" if language=="ar" else "en"}.{index}'
