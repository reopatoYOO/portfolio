import streamlit as st
import pandas as pd
import openpyxl
import datetime
# 엑셀에서 은행명/계좌명 자동 등록
def load_bank_accounts_from_excel(filepath):
	try:
		df = pd.read_excel(filepath, engine='openpyxl')
	except Exception:
		df = pd.read_excel(filepath, engine='xlrd')
	# 예시: 은행명, 계좌명 컬럼이 존재한다고 가정
	banks = df['은행명'].unique().tolist()
	accounts = df[['은행명','계좌명']].drop_duplicates().values.tolist()
	return accounts

# Streamlit multi-page 구조
def main():
	st.set_page_config(page_title="자산 관리 포트폴리오", layout="wide")
	menu = st.sidebar.radio("페이지 선택", ["월별 자산 입력", "통계 데이터", "그래프 데이터"])
	if menu == "월별 자산 입력":
		asset_input_page()
	elif menu == "통계 데이터":
		stats_page()
	elif menu == "그래프 데이터":
		graph_page()

import streamlit as st
import pandas as pd
import datetime

# 은행/계좌명 하드코딩
ACCOUNTS = [
	('국민', '국민-주거래'), ('국민', '국민-예비'), ('신한', '신한-주거래'), ('신한', '신한-예비'),
	('카카오', '카카오-주거래'), ('카카오', '카카오-예비'), ('토스', '토스-주거래'), ('토스', '토스-예비'),
	('NH', 'NH-주거래'), ('NH', 'NH-예비'), ('삼성증권', '삼성-투자'), ('NH투자증권', 'NH-투자'),
	('미래에셋', '미래-투자'), ('KB증권', 'KB-투자'), ('신한금융투자', '신한-투자'), ('카카오페이증권', '카카오-투자'),
	('토스증권', '토스-투자'), ('삼성생명', '삼성-보장'), ('한화생명', '한화-보장'), ('교보생명', '교보-보장'),
	('신한생명', '신한-보장'), ('NH생명', 'NH-보장'), ('카카오손해보험', '카카오-보장'), ('토스손해보험', '토스-보장'),
]

def get_subgroup(account):
	if '예비' in account:
		return '예비자산'
	elif '투자' in account:
		return '투자자산'
	elif '보장' in account:
		return '보장자산'
	elif '주거래' in account:
		return '주거'
	else:
		return '기타'

def main():
	st.set_page_config(page_title="자산관리", layout="wide")
	month = st.date_input("입력 월", value=datetime.date.today())
	csv_path = f"자산_{month}.csv"
	# 데이터프레임 초기화 및 CSV 자동 로드
	if f"asset_{month}" not in st.session_state:
		df = pd.DataFrame([
			{'번호': i+1, '은행명': a[0], '계좌명': a[1], 'subgroup': get_subgroup(a[1]), '금액': 0.0, '입력월': month}
			for i, a in enumerate(ACCOUNTS)
		])
		try:
			loaded = pd.read_csv(csv_path, encoding='utf-8-sig')
			st.session_state[f"asset_{month}"] = loaded.copy()
		except Exception:
			st.session_state[f"asset_{month}"] = df.copy()
	df = st.session_state[f"asset_{month}"]
	# 표만 표시
	edited_df = st.data_editor(df, num_rows="fixed", use_container_width=True, key=f"asset_table_{month}")
	save = st.button("저장")
	if save:
		st.session_state[f"asset_{month}"] = edited_df.copy()
		edited_df.to_csv(csv_path, index=False, encoding='utf-8-sig')

if __name__ == "__main__":
	main()

def input_assets():
	records = []
	print("자산 입력 (종료하려면 엔터)")
	while True:
		bank = input("은행명: ")
		if not bank:
			break
		account = input("계좌명: ")
		subgroup = input(f"subgroup({', '.join(SUBGROUPS)}): ")
		amount = float(input("금액: "))
		date = input("입력일자(YYYY-MM-DD): ")
		records.append(AssetRecord(bank, account, subgroup, amount, date))
	return records

def save_assets(records, filename):
	with open(filename, 'w', newline='', encoding='utf-8') as f:
		writer = csv.writer(f)
		writer.writerow(['bank', 'account', 'subgroup', 'amount', 'date'])
		for r in records:
			writer.writerow([r.bank, r.account, r.subgroup, r.amount, r.date])

def load_assets(filename):
	records = []
	with open(filename, 'r', encoding='utf-8') as f:
		reader = csv.DictReader(f)
		for row in reader:
			records.append(AssetRecord(row['bank'], row['account'], row['subgroup'], float(row['amount']), row['date']))
	return records

def calc_subgroup_totals(records):
	totals = defaultdict(float)
	for r in records:
		totals[r.subgroup] += r.amount
	return totals

def calc_total(records):
	return sum(r.amount for r in records)

def calc_investment_return(current_records, prev_records):
	curr = sum(r.amount for r in current_records if r.subgroup == '투자자산')
	prev = sum(r.amount for r in prev_records if r.subgroup == '투자자산')
	if prev == 0:
		return None
	return (curr - prev) / prev * 100

def compare_assets(current_records, prev_records):
	curr_total = calc_total(current_records)
	prev_total = calc_total(prev_records)
	diff = curr_total - prev_total
	rate = (diff / prev_total * 100) if prev_total else None
	return diff, rate

def yearly_trend(records_list):
	# records_list: [month1_records, month2_records, ...]
	trend = [calc_total(records) for records in records_list]
	return trend

def predict_future(trend, months=12):
	# 단순 선형 회귀 예측
	x = np.arange(len(trend))
	y = np.array(trend)
	coef = np.polyfit(x, y, 1)
	pred = np.polyval(coef, np.arange(len(trend), len(trend)+months))
	return pred

# 모든 함수 정의 이후에 streamlit_input_assets 정의
def streamlit_input_assets():
	# 표만 표시
	if 'asset_df' not in st.session_state:
		import pandas as pd
		st.session_state.asset_df = pd.DataFrame({
			'은행명': [''],
			'계좌명': [''],
			'subgroup': ['예비자산'],
			'금액': [0.0],
			'입력일자': [datetime.date.today()]
		})
	df_key = f"asset_table_{st.session_state.asset_df.shape[0]}_{st.session_state.asset_df.shape[1]}"
	df = st.data_editor(
		st.session_state.asset_df,
		num_rows="dynamic",
		use_container_width=True,
		key=df_key
	)
	if not df.empty:
		st.session_state.asset_df = df.copy()
if __name__ == "__main__":
	import sys
	if len(sys.argv) > 1 and sys.argv[1] == "streamlit":
		streamlit_input_assets()
	else:
		records = input_assets()
		save_assets(records, 'assets.csv')
		loaded = load_assets('assets.csv')
		totals = calc_subgroup_totals(loaded)
		print("subgroup별 총합:", totals)
		print("전체 자산 총합:", calc_total(loaded))
		# 전달 자산 비교, 투자자산 수익률 등은 이전 달 데이터와 비교하여 사용
		# 연간 추이 및 미래 예측은 월별 데이터 누적 후 사용
# 자산관리 프로그램
import csv
import datetime
from collections import defaultdict
import numpy as np

# subgroup 정의
SUBGROUPS = ['예비자산', '은퇴자산', '주거', '투자자산', '보장자산']

# 데이터 구조 예시
class AssetRecord:
	def __init__(self, bank, account, subgroup, amount, date):
		self.bank = bank
		self.account = account
		self.subgroup = subgroup
		self.amount = amount
		self.date = date

def input_assets():
	records = []
	print("자산 입력 (종료하려면 엔터)")
	while True:
		bank = input("은행명: ")
		if not bank:
			break
		account = input("계좌명: ")
		subgroup = input(f"subgroup({', '.join(SUBGROUPS)}): ")
		amount = float(input("금액: "))
		date = input("입력일자(YYYY-MM-DD): ")
		records.append(AssetRecord(bank, account, subgroup, amount, date))
	return records

def save_assets(records, filename):
	with open(filename, 'w', newline='', encoding='utf-8') as f:
		writer = csv.writer(f)
		writer.writerow(['bank', 'account', 'subgroup', 'amount', 'date'])
		for r in records:
			writer.writerow([r.bank, r.account, r.subgroup, r.amount, r.date])

def load_assets(filename):
	records = []
	with open(filename, 'r', encoding='utf-8') as f:
		reader = csv.DictReader(f)
		for row in reader:
			records.append(AssetRecord(row['bank'], row['account'], row['subgroup'], float(row['amount']), row['date']))
	return records

def calc_subgroup_totals(records):
	totals = defaultdict(float)
	for r in records:
		totals[r.subgroup] += r.amount
	return totals

def calc_total(records):
	return sum(r.amount for r in records)

def calc_investment_return(current_records, prev_records):
	curr = sum(r.amount for r in current_records if r.subgroup == '투자자산')
	prev = sum(r.amount for r in prev_records if r.subgroup == '투자자산')
	if prev == 0:
		return None
	return (curr - prev) / prev * 100

def compare_assets(current_records, prev_records):
	curr_total = calc_total(current_records)
	prev_total = calc_total(prev_records)
	diff = curr_total - prev_total
	rate = (diff / prev_total * 100) if prev_total else None
	return diff, rate

def yearly_trend(records_list):
	# records_list: [month1_records, month2_records, ...]
	trend = [calc_total(records) for records in records_list]
	return trend

def predict_future(trend, months=12):
	# 단순 선형 회귀 예측
	x = np.arange(len(trend))
	y = np.array(trend)
	coef = np.polyfit(x, y, 1)
	pred = np.polyval(coef, np.arange(len(trend), len(trend)+months))
	return pred

if __name__ == "__main__":
	# 예시 실행
	records = input_assets()
	save_assets(records, 'assets.csv')
	loaded = load_assets('assets.csv')
	totals = calc_subgroup_totals(loaded)
	print("subgroup별 총합:", totals)
	print("전체 자산 총합:", calc_total(loaded))
	# 전달 자산 비교, 투자자산 수익률 등은 이전 달 데이터와 비교하여 사용
	# 연간 추이 및 미래 예측은 월별 데이터 누적 후 사용
