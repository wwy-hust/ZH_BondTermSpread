// API基础URL（使用相对路径，因为前后端在同一服务器）
const API_BASE_URL = '';

// 图表实例
let chartInstance = null;

// 当前数据
let currentData = {
    bond_1y: [],
    bond_10y: [],
    spread: []
};

// 初始化
document.addEventListener('DOMContentLoaded', function() {
    initChart();
    setupEventListeners();
    loadData();
});

// 初始化ECharts图表
function initChart() {
    const chartContainer = document.getElementById('chart-container');
    chartInstance = echarts.init(chartContainer);
    
    // 设置初始配置
    const option = {
        title: {
            text: '国债期限利差变动情况',
            left: 'center',
            textStyle: {
                fontSize: 18,
                fontWeight: 'bold'
            }
        },
        tooltip: {
            trigger: 'axis',
            axisPointer: {
                type: 'cross'
            },
            formatter: function(params) {
                let result = params[0].axisValue + '<br/>';
                params.forEach(function(item) {
                    result += item.marker + item.seriesName + ': ' + item.value.toFixed(4) + '%<br/>';
                });
                return result;
            }
        },
        legend: {
            data: ['一年期国债收益率', '十年期国债收益率', '利差（十年期-一年期）'],
            top: 40,
            left: 'center'
        },
        grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            top: '15%',
            containLabel: true
        },
        xAxis: {
            type: 'category',
            boundaryGap: false,
            data: [],
            axisLabel: {
                rotate: 45,
                formatter: function(value) {
                    return value;
                }
            }
        },
        yAxis: {
            type: 'value',
            name: '收益率 (%)',
            axisLabel: {
                formatter: '{value}%'
            }
        },
        dataZoom: [
            {
                type: 'inside',
                start: 0,
                end: 100,
                xAxisIndex: 0
            },
            {
                type: 'slider',
                start: 0,
                end: 100,
                height: 20,
                xAxisIndex: 0,
                handleStyle: {
                    color: '#5470c6'
                },
                dataBackground: {
                    areaStyle: {
                        color: 'rgba(84, 112, 198, 0.2)'
                    }
                },
                selectedDataBackground: {
                    areaStyle: {
                        color: 'rgba(84, 112, 198, 0.4)'
                    }
                }
            }
        ],
        series: [
            {
                name: '一年期国债收益率',
                type: 'line',
                data: [],
                smooth: true,
                lineStyle: {
                    width: 2
                },
                itemStyle: {
                    color: '#5470c6'
                }
            },
            {
                name: '十年期国债收益率',
                type: 'line',
                data: [],
                smooth: true,
                lineStyle: {
                    width: 2
                },
                itemStyle: {
                    color: '#91cc75'
                }
            },
            {
                name: '利差（十年期-一年期）',
                type: 'line',
                data: [],
                smooth: true,
                lineStyle: {
                    width: 2
                },
                itemStyle: {
                    color: '#fac858'
                }
            }
        ]
    };
    
    chartInstance.setOption(option);
    
    // 监听dataZoom事件，确保拖动滚动条时图表正确更新
    chartInstance.on('dataZoom', function(params) {
        // dataZoom事件触发时，图表会自动更新，这里可以添加额外的处理逻辑
        // 如果需要，可以在这里保存当前的缩放状态
    });
    
    // 响应式调整
    window.addEventListener('resize', function() {
        chartInstance.resize();
    });
}

// 设置事件监听器
function setupEventListeners() {
    // 曲线开关
    document.getElementById('toggle-bond1y').addEventListener('change', updateChart);
    document.getElementById('toggle-bond10y').addEventListener('change', updateChart);
    document.getElementById('toggle-spread').addEventListener('change', updateChart);
    
    // 更新按钮
    document.getElementById('update-btn').addEventListener('click', updateData);
}

// 加载数据
async function loadData() {
    showStatus('正在加载数据...', 'loading');
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/data`);
        const data = await response.json();
        
        // 检查数据完整性
        const hasBond1y = data.bond_1y && data.bond_1y.length > 0;
        const hasBond10y = data.bond_10y && data.bond_10y.length > 0;
        
        if (data.success) {
            currentData = {
                bond_1y: data.bond_1y || [],
                bond_10y: data.bond_10y || [],
                spread: data.spread || []
            };
            
            // 检查数据完整性并提示
            if (!hasBond1y && hasBond10y) {
                showStatus('警告: 一年期国债收益率数据缺失，请点击"更新数据"按钮重新获取', 'error');
            } else if (hasBond1y && !hasBond10y) {
                showStatus('警告: 十年期国债收益率数据缺失，请点击"更新数据"按钮重新获取', 'error');
            } else if (!hasBond1y && !hasBond10y) {
                showStatus('数据加载失败: 没有可用数据，请点击"更新数据"按钮', 'error');
            } else {
                showStatus('数据加载成功', 'success');
            }
            
            updateChart();
        } else {
            showStatus('数据加载失败: ' + (data.error || '未知错误'), 'error');
        }
        
        // 在控制台输出调试信息
        console.log('数据加载结果:', {
            bond_1y: hasBond1y ? `${data.bond_1y.length}条` : '无数据',
            bond_10y: hasBond10y ? `${data.bond_10y.length}条` : '无数据',
            spread: data.spread ? `${data.spread.length}条` : '无数据'
        });
    } catch (error) {
        console.error('加载数据失败:', error);
        showStatus('加载数据失败: ' + error.message, 'error');
    }
}

// 更新数据
async function updateData() {
    const updateBtn = document.getElementById('update-btn');
    updateBtn.disabled = true;
    updateBtn.textContent = '更新中...';
    showStatus('正在更新数据...', 'loading');
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/update`, {
            method: 'POST'
        });
        const data = await response.json();
        
        if (data.success) {
            currentData = {
                bond_1y: data.bond_1y || [],
                bond_10y: data.bond_10y || [],
                spread: data.spread || []
            };
            updateChart();
            showStatus('数据更新成功', 'success');
        } else {
            showStatus('数据更新失败: ' + (data.error || '未知错误'), 'error');
        }
    } catch (error) {
        console.error('更新数据失败:', error);
        showStatus('更新数据失败: ' + error.message, 'error');
    } finally {
        updateBtn.disabled = false;
        updateBtn.textContent = '更新数据';
    }
}

// 更新图表
function updateChart() {
    if (!chartInstance) return;
    
    // 获取开关状态
    const showBond1y = document.getElementById('toggle-bond1y').checked;
    const showBond10y = document.getElementById('toggle-bond10y').checked;
    const showSpread = document.getElementById('toggle-spread').checked;
    
    // 合并所有日期并排序
    const allDates = new Set();
    currentData.bond_1y.forEach(item => allDates.add(item.date));
    currentData.bond_10y.forEach(item => allDates.add(item.date));
    currentData.spread.forEach(item => allDates.add(item.date));
    
    const sortedDates = Array.from(allDates).sort();
    
    // 创建日期到值的映射
    const bond1yMap = new Map(currentData.bond_1y.map(item => [item.date, item.value]));
    const bond10yMap = new Map(currentData.bond_10y.map(item => [item.date, item.value]));
    const spreadMap = new Map(currentData.spread.map(item => [item.date, item.value]));
    
    // 准备数据
    const bond1yData = sortedDates.map(date => {
        return bond1yMap.has(date) ? bond1yMap.get(date) : null;
    });
    
    const bond10yData = sortedDates.map(date => {
        return bond10yMap.has(date) ? bond10yMap.get(date) : null;
    });
    
    const spreadData = sortedDates.map(date => {
        return spreadMap.has(date) ? spreadMap.get(date) : null;
    });
    
    // 获取当前的dataZoom状态，以便在更新时保留用户的缩放选择
    const currentOption = chartInstance.getOption();
    let preservedDataZoom = null;
    if (currentOption && currentOption.dataZoom && currentOption.dataZoom.length > 0) {
        // 保留slider类型的dataZoom状态（用户拖动的滚动条）
        preservedDataZoom = currentOption.dataZoom.map(zoom => {
            if (zoom.type === 'slider') {
                return {
                    type: 'slider',
                    start: zoom.start !== undefined ? zoom.start : 0,
                    end: zoom.end !== undefined ? zoom.end : 100,
                    height: 20,
                    xAxisIndex: 0,
                    handleStyle: {
                        color: '#5470c6'
                    },
                    dataBackground: {
                        areaStyle: {
                            color: 'rgba(84, 112, 198, 0.2)'
                        }
                    },
                    selectedDataBackground: {
                        areaStyle: {
                            color: 'rgba(84, 112, 198, 0.4)'
                        }
                    }
                };
            } else if (zoom.type === 'inside') {
                return {
                    type: 'inside',
                    start: zoom.start !== undefined ? zoom.start : 0,
                    end: zoom.end !== undefined ? zoom.end : 100,
                    xAxisIndex: 0
                };
            }
            return zoom;
        });
    }
    
    // 更新图表
    const option = {
        xAxis: {
            data: sortedDates
        },
        series: [
            {
                name: '一年期国债收益率',
                data: showBond1y ? bond1yData : [],
                show: showBond1y
            },
            {
                name: '十年期国债收益率',
                data: showBond10y ? bond10yData : [],
                show: showBond10y
            },
            {
                name: '利差（十年期-一年期）',
                data: showSpread ? spreadData : [],
                show: showSpread
            }
        ]
    };
    
    // 如果存在dataZoom状态，保留它
    if (preservedDataZoom) {
        option.dataZoom = preservedDataZoom;
    }
    
    // 使用默认的合并策略（notMerge: false），这样可以保留dataZoom的交互状态
    chartInstance.setOption(option);
}

// 显示状态信息
function showStatus(message, type = '') {
    const statusEl = document.getElementById('status');
    statusEl.textContent = message;
    statusEl.className = 'status ' + type;
    
    // 3秒后清除成功/错误消息
    if (type === 'success' || type === 'error') {
        setTimeout(() => {
            if (statusEl.textContent === message) {
                statusEl.textContent = '';
                statusEl.className = 'status';
            }
        }, 3000);
    }
}

