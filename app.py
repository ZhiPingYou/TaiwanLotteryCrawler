from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from TaiwanLottery import TaiwanLotteryCrawler
import datetime
import requests
from requests.packages.urllib3.exceptions import InsecureRequestWarning

# 禁用 requests 的 SSL 警告
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

# 猴子補丁 requests.Session.request 方法，強制 verify=False
original_request = requests.Session.request

def new_request(self, method, url, **kwargs):
    kwargs['verify'] = False
    return original_request(self, method, url, **kwargs)

requests.Session.request = new_request

app = Flask(__name__)
CORS(app) # 允許跨域請求

@app.route('/')
def serve_index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('.', path)

lottery_crawler = TaiwanLotteryCrawler()

@app.route('/api/lottery_data', methods=['GET'])
def get_lottery_data():
    lottery_type = request.args.get('type')
    start_date_str = request.args.get('start_date')
    end_date_str = request.args.get('end_date')
    start_year_str = request.args.get('start_year')
    end_year_str = request.args.get('end_year')

    print(f"Received request: type={lottery_type}, start_date={start_date_str}, end_date={end_date_str}, start_year={start_year_str}, end_year={end_year_str}")

    if not lottery_type:
        return jsonify({'error': 'Missing lottery type'}), 400

    all_data = []
    start_date = None
    end_date = None

    if start_date_str and end_date_str: # 按日期區間查詢
        try:
            start_date = datetime.datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.datetime.strptime(end_date_str, '%Y-%m-%d').date()
            print(f"Parsed dates: start={start_date}, end={end_date}")
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD.'}), 400

        if start_date > end_date:
            return jsonify({'error': 'Start date cannot be after end date.'}), 400

        # 獲取所有相關月份的資料
        current_date = start_date
        while current_date <= end_date:
            year = str(current_date.year)
            month = str(current_date.month).zfill(2)

            print(f"Fetching data for {year}-{month}...")
            try:
                monthly_data = []
                if lottery_type == 'super_lotto':
                    monthly_data = lottery_crawler.super_lotto([year, month])
                elif lottery_type == 'lotto649':
                    monthly_data = lottery_crawler.lotto649([year, month])
                elif lottery_type == 'daily_cash':
                    monthly_data = lottery_crawler.daily_cash([year, month])
                # 可以根據需要添加其他彩券類型
                else:
                    return jsonify({'error': 'Unsupported lottery type'}), 400
                all_data.extend(monthly_data)
                print(f"Fetched {len(monthly_data)} records for {year}-{month}.")
            except Exception as e:
                # 處理爬取失敗的情況，例如月份沒有資料
                print(f"Error fetching data for {year}-{month}: {e}")

            # 移動到下一個月
            if current_date.month == 12:
                current_date = current_date.replace(year=current_date.year + 1, month=1, day=1)
            else:
                current_date = current_date.replace(month=current_date.month + 1, day=1)

    elif start_year_str and end_year_str: # 按年份區間查詢
        try:
            start_year = int(start_year_str)
            end_year = int(end_year_str)
            print(f"Parsed years: start={start_year}, end={end_year}")
        except ValueError:
            return jsonify({'error': 'Invalid year format. Must be integers.'}), 400

        if start_year > end_year:
            return jsonify({'error': 'Start year cannot be after end year.'}), 400

        for year_to_fetch in range(start_year, end_year + 1):
            for month_to_fetch in range(1, 13):
                year_str = str(year_to_fetch)
                month_str = str(month_to_fetch).zfill(2)
                print(f"Fetching data for {year_str}-{month_str}...")
                try:
                    monthly_data = []
                    if lottery_type == 'super_lotto':
                        monthly_data = lottery_crawler.super_lotto([year_str, month_str])
                    elif lottery_type == 'lotto649':
                        monthly_data = lottery_crawler.lotto649([year_str, month_str])
                    elif lottery_type == 'daily_cash':
                        monthly_data = lottery_crawler.daily_cash([year_str, month_str])
                    else:
                        return jsonify({'error': 'Unsupported lottery type'}), 400
                    all_data.extend(monthly_data)
                    print(f"Fetched {len(monthly_data)} records for {year_str}-{month_str}.")
                except Exception as e:
                    print(f"Error fetching data for {year_str}-{month_str}: {e}")

    else: # 查詢所有歷史資料
        print("Fetching ALL historical data (this may take a long time)...")
        current_year = datetime.datetime.now().year
        for year_to_fetch in range(2000, current_year + 1):
            for month_to_fetch in range(1, 13):
                year_str = str(year_to_fetch)
                month_str = str(month_to_fetch).zfill(2)
                print(f"Fetching data for {year_str}-{month_str}...")
                try:
                    monthly_data = []
                    if lottery_type == 'super_lotto':
                        monthly_data = lottery_crawler.super_lotto([year_str, month_str])
                    elif lottery_type == 'lotto649':
                        monthly_data = lottery_crawler.lotto649([year_str, month_str])
                    elif lottery_type == 'daily_cash':
                        monthly_data = lottery_crawler.daily_cash([year_str, month_str])
                    else:
                        return jsonify({'error': 'Unsupported lottery type'}), 400
                    all_data.extend(monthly_data)
                    print(f"Fetched {len(monthly_data)} records for {year_str}-{month_str}.")
                except Exception as e:
                    print(f"Error fetching data for {year_str}-{month_str}: {e}")

    print(f"Total records fetched before filtering: {len(all_data)}")

    # 過濾資料，只保留在指定日期範圍內的紀錄 (僅在日期區間查詢時才需要過濾)
    filtered_data = []
    if start_date_str and end_date_str: # 如果是日期區間查詢，則進行日期過濾
        for record in all_data:
            print(f"Processing record for date filtering: {record}") # 打印原始記錄
            draw_date_str = record.get('開獎日期')
            print(f"  DrawDate string: {draw_date_str}")
            if draw_date_str:
                try:
                    draw_date = datetime.datetime.strptime(draw_date_str, '%Y-%m-%dT%H:%M:%S').date()
                    print(f"  Parsed DrawDate: {draw_date}")
                    if start_date <= draw_date <= end_date:
                        filtered_data.append(record)
                        print(f"  Record added to filtered_data.")
                except ValueError:
                    print(f"Warning: Could not parse DrawDate: {draw_date_str}")
                    continue
    else: # 如果是年份區間查詢或所有歷史資料查詢，則不需要額外日期過濾
        filtered_data = all_data

    print(f"Total records after filtering: {len(filtered_data)}")

    if not filtered_data:
        return jsonify({'message': '沒有找到符合條件的資料'}), 200

    # 找出最早和最晚的開獎日期
    all_draw_dates = [datetime.datetime.strptime(record.get('開獎日期'), '%Y-%m-%dT%H:%M:%S').date() for record in filtered_data if record.get('開獎日期')]
    first_draw_date = min(all_draw_dates).strftime('%Y-%m-%dT%H:%M:%S') if all_draw_dates else None
    last_draw_date = max(all_draw_dates).strftime('%Y-%m-%dT%H:%M:%S') if all_draw_dates else None

    # 統計號碼出現次數
    if lottery_type == 'super_lotto':
        number_counts_first_area = {}
        number_counts_second_area = {}
        for record in filtered_data:
            first_area_numbers = record.get('第一區', [])
            second_area_number = record.get('第二區')

            for num in first_area_numbers:
                if num is not None:
                    num_str = str(num)
                    number_counts_first_area[num_str] = number_counts_first_area.get(num_str, 0) + 1

            if second_area_number is not None:
                num_str = str(second_area_number)
                number_counts_second_area[num_str] = number_counts_second_area.get(num_str, 0) + 1

        sorted_counts_first_area = sorted([{'number': k, 'count': v} for k, v in number_counts_first_area.items()], key=lambda x: int(x['number']))
        sorted_counts_second_area = sorted([{'number': k, 'count': v} for k, v in number_counts_second_area.items()], key=lambda x: int(x['number']))

        # 依出現次數排序以供推薦
        by_count_first_area = sorted(number_counts_first_area.items(), key=lambda item: item[1], reverse=True)
        by_count_second_area = sorted(number_counts_second_area.items(), key=lambda item: item[1], reverse=True)

        recommended_numbers = {
            "most_frequent_set": {
                "first_area": [item[0] for item in by_count_first_area[:6]],
                "second_area": by_count_second_area[0][0] if by_count_second_area else None
            },
            "least_frequent_set": {
                "first_area": [item[0] for item in by_count_first_area[-6:]],
                "second_area": by_count_second_area[-1][0] if by_count_second_area else None
            }
        }

        return jsonify({
            'first_area': sorted_counts_first_area,
            'second_area': sorted_counts_second_area,
            'total_draws_count': len(filtered_data),
            'first_draw_date': first_draw_date,
            'last_draw_date': last_draw_date,
            'recommended_numbers': recommended_numbers
        })

    else:
        number_counts = {}
        for record in filtered_data:
            if lottery_type == 'lotto649':
                numbers = record.get('獎號', []) + [record.get('特別號')]
            elif lottery_type == 'daily_cash':
                numbers = record.get('獎號', [])
            else:
                continue

            for num in numbers:
                if num is not None:
                    num_str = str(num)
                    number_counts[num_str] = number_counts.get(num_str, 0) + 1

        sorted_counts = sorted([{'number': k, 'count': v} for k, v in number_counts.items()], key=lambda x: int(x['number']))
        
        # 依出現次數排序以供推薦
        by_count = sorted(number_counts.items(), key=lambda item: item[1], reverse=True)
        
        num_to_recommend = 0
        if lottery_type == 'lotto649':
            num_to_recommend = 6
        elif lottery_type == 'daily_cash':
            num_to_recommend = 5

        recommended_numbers = {
            "most_frequent_set": [item[0] for item in by_count[:num_to_recommend]],
            "least_frequent_set": [item[0] for item in by_count[-num_to_recommend:]]
        }

        return jsonify({
            'sorted_counts': sorted_counts,
            'total_draws_count': len(filtered_data),
            'first_draw_date': first_draw_date,
            'last_draw_date': last_draw_date,
            'recommended_numbers': recommended_numbers
        })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
