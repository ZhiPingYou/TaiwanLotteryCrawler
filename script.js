document.addEventListener('DOMContentLoaded', () => {
    const lotteryTypeSelect = document.getElementById('lottery-type');
    const queryTypeRadios = document.querySelectorAll('input[name="query-type"]');
    const dateRangeControls = document.getElementById('date-range-controls');
    const yearRangeControls = document.getElementById('year-range-controls');
    const normalLotteryResults = document.getElementById('normal-lottery-results');
    const superLottoResults = document.getElementById('super-lotto-results');

    const startDateInput = document.getElementById('start-date');
    const endDateInput = document.getElementById('end-date');
    const startYearInput = document.getElementById('start-year');
    const endYearInput = document.getElementById('end-year');
    const fetchDataButton = document.getElementById('fetch-data');
    const messageParagraph = document.getElementById('message');
    const topNumbersTableBody = document.querySelector('#top-numbers-table tbody');
    const bottomNumbersTableBody = document.querySelector('#bottom-numbers-table tbody');
    const totalRecordsInfo = document.getElementById('total-records-info');

    const superLottoFirstAreaTopTableBody = document.querySelector('#super-lotto-first-area-top-table tbody');
    const superLottoFirstAreaBottomTableBody = document.querySelector('#super-lotto-first-area-bottom-table tbody');
    const superLottoSecondAreaTopTableBody = document.querySelector('#super-lotto-second-area-top-table tbody');
    const superLottoSecondAreaBottomTableBody = document.querySelector('#super-lotto-second-area-bottom-table tbody');

    const queryInfoDiv = document.getElementById('query-info');
    const queryDetailsP = document.getElementById('query-details');
    const drawDatesP = document.getElementById('draw-dates');
    const recommendationsDiv = document.getElementById('recommendations');
    const mostFrequentNumbersP = document.getElementById('most-frequent-numbers');
    const leastFrequentNumbersP = document.getElementById('least-frequent-numbers');
    const loader = document.getElementById('loader');

    // 監聽查詢類型單選按鈕的變化
    queryTypeRadios.forEach(radio => {
        radio.addEventListener('change', (event) => {
            const selectedType = event.target.value;
            dateRangeControls.style.display = 'none';
            yearRangeControls.style.display = 'none';

            if (selectedType === 'date-range') {
                dateRangeControls.style.display = 'block';
            } else if (selectedType === 'year-range') {
                yearRangeControls.style.display = 'block';
            }
            // 如果是 all-history，則兩個都隱藏
        });
    });

    fetchDataButton.addEventListener('click', fetchData);

    async function fetchData() {
        // --- 清空舊資料 ---
        messageParagraph.textContent = '';
        topNumbersTableBody.innerHTML = '';
        bottomNumbersTableBody.innerHTML = '';
        totalRecordsInfo.textContent = '';
        superLottoFirstAreaTopTableBody.innerHTML = '';
        superLottoFirstAreaBottomTableBody.innerHTML = '';
        superLottoSecondAreaTopTableBody.innerHTML = '';
        superLottoSecondAreaBottomTableBody.innerHTML = '';
        normalLotteryResults.style.display = 'none';
        superLottoResults.style.display = 'none';
        queryInfoDiv.style.display = 'none';
        queryDetailsP.textContent = '';
        drawDatesP.textContent = '';
        recommendationsDiv.style.display = 'none';
        mostFrequentNumbersP.textContent = '';
        leastFrequentNumbersP.textContent = '';


        const lotteryType = lotteryTypeSelect.value;
        const selectedQueryType = document.querySelector('input[name="query-type"]:checked').value;
        const lotteryTypeText = lotteryTypeSelect.options[lotteryTypeSelect.selectedIndex].text;


        if (!lotteryType) {
            messageParagraph.textContent = '請選擇彩券類型。';
            return;
        }

        let url = `http://127.0.0.1:5000/api/lottery_data?type=${lotteryType}`;
        let queryDescription = `彩券類型: ${lotteryTypeText}`;


        if (selectedQueryType === 'date-range') {
            const startDate = startDateInput.value;
            const endDate = endDateInput.value;

            if (!startDate || !endDate) {
                messageParagraph.textContent = '請選擇開始日期和結束日期。';
                return;
            }

            if (new Date(startDate) > new Date(endDate)) {
                messageParagraph.textContent = '開始日期不能晚於結束日期。';
                return;
            }
            url += `&start_date=${startDate}&end_date=${endDate}`;
            queryDescription += `, 日期區間: ${startDate} 至 ${endDate}`;
        } else if (selectedQueryType === 'year-range') {
            const startYear = startYearInput.value;
            const endYear = endYearInput.value;

            if (!startYear || !endYear) {
                messageParagraph.textContent = '請輸入開始年份和結束年份。';
                return;
            }

            if (parseInt(startYear) > parseInt(endYear)) {
                messageParagraph.textContent = '開始年份不能晚於結束年份。';
                return;
            }
            url += `&start_year=${startYear}&end_year=${endYear}`;
            queryDescription += `, 年份區間: ${startYear} 至 ${endYear}`;
        } else if (selectedQueryType === 'all-history') {
            queryDescription += ', 查詢所有歷史資料';
        }

        messageParagraph.textContent = '正在獲取資料...';
        loader.style.display = 'flex';

        try {
            const response = await fetch(url);
            const data = await response.json();

            if (response.ok) {
                messageParagraph.textContent = ''; // 清除「正在獲取資料...」的訊息

                if (data.message) {
                    messageParagraph.textContent = data.message;
                    return;
                }

                // --- 顯示查詢資訊 ---
                queryInfoDiv.style.display = 'block';
                queryDetailsP.textContent = queryDescription;
                if (data.first_draw_date && data.last_draw_date) {
                    const firstDate = new Date(data.first_draw_date).toLocaleDateString();
                    const lastDate = new Date(data.last_draw_date).toLocaleDateString();
                    drawDatesP.textContent = `開獎日期區間: ${firstDate} ~ ${lastDate}`;
                }
                totalRecordsInfo.textContent = `共查詢到 ${data.total_draws_count} 組開獎號碼。`;


                // --- 顯示統計結果 ---
                if (lotteryType === 'super_lotto') {
                    superLottoResults.style.display = 'grid';
                    renderTable(superLottoFirstAreaTopTableBody, data.first_area, 'desc', 10);
                    renderTable(superLottoFirstAreaBottomTableBody, data.first_area, 'asc', 10);
                    renderTable(superLottoSecondAreaTopTableBody, data.second_area, 'desc', 10);
                    renderTable(superLottoSecondAreaBottomTableBody, data.second_area, 'asc', 10);
                } else {
                    normalLotteryResults.style.display = 'flex';
                    renderTable(topNumbersTableBody, data.sorted_counts, 'desc', 10);
                    renderTable(bottomNumbersTableBody, data.sorted_counts, 'asc', 10);
                }

                if (data.recommended_numbers) {
                    renderRecommendations(data.recommended_numbers, lotteryType);
                }

            } else {
                messageParagraph.textContent = `錯誤: ${data.error || '未知錯誤'}`;
            }
        } catch (error) {
            console.error('Error fetching data:', error);
            messageParagraph.textContent = '獲取資料失敗，請檢查後端服務是否運行。';
        } finally {
            loader.style.display = 'none';
        }
    }

    function renderTable(tbody, data, sortOrder, limit) {
        tbody.innerHTML = ''; // 清空表格
        if (!data) return;

        const sortedData = [...data].sort((a, b) => {
            return sortOrder === 'desc' ? b.count - a.count : a.count - b.count;
        });

        for (let i = 0; i < Math.min(limit, sortedData.length); i++) {
            const item = sortedData[i];
            const row = tbody.insertRow();
            const numberCell = row.insertCell();
            const countCell = row.insertCell();
            numberCell.textContent = item.number;
            countCell.textContent = item.count;
        }
    }

    function renderRecommendations(recommendations, lotteryType) {
        recommendationsDiv.style.display = 'block';

        const mostFrequent = recommendations.most_frequent_set;
        const leastFrequent = recommendations.least_frequent_set;

        // Helper function to sort numbers numerically
        const sortNumbers = (arr) => arr.sort((a, b) => parseInt(a, 10) - parseInt(b, 10));

        if (lotteryType === 'super_lotto') {
            sortNumbers(mostFrequent.first_area);
            sortNumbers(leastFrequent.first_area);
            mostFrequentNumbersP.textContent = `第一區: ${mostFrequent.first_area.join(', ')} | 第二區: ${mostFrequent.second_area}`;
            leastFrequentNumbersP.textContent = `第一區: ${leastFrequent.first_area.join(', ')} | 第二區: ${leastFrequent.second_area}`;
        } else {
            sortNumbers(mostFrequent);
            sortNumbers(leastFrequent);
            mostFrequentNumbersP.textContent = mostFrequent.join(', ');
            leastFrequentNumbersP.textContent = leastFrequent.join(', ');
        }
    }
});