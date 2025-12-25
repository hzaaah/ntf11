import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# 设置页面标题
st.title('企业数字化转型指数查询系统')

# 读取Excel数据
try:
    df = pd.read_excel('两版合并后的年报数据_完整版.xlsx')
    
    # 数据预处理
    df['股票代码'] = df['股票代码'].astype(str)
    df = df.sort_values(['股票代码', '年份'])
    
    # 获取唯一的股票代码和年份列表
    stock_codes = df['股票代码'].unique().tolist()
    years = sorted(df['年份'].unique().tolist())
    
    # 创建侧边栏用于用户输入
    st.sidebar.header('查询参数')
    # 设置默认值：股票代码600000，年份1999
    default_stock = '600000' if '600000' in stock_codes and stock_codes else (stock_codes[0] if stock_codes else '')
    default_year = 1999 if 1999 in years and years else (years[0] if years else '')
    
    # 将股票代码选择框改为搜索框
    selected_stock = st.sidebar.text_input('股票代码搜索', value=default_stock, placeholder='输入股票代码，如600000')
    selected_year = st.sidebar.selectbox('选择年份', years, index=years.index(default_year))
    
    # 添加查询按钮
    search_button = st.sidebar.button('查询', key='search_button')
    
    # 创建左右分栏布局，调整比例使右侧有足够空间
    left_col, right_col = st.columns([1, 3])
    
    # 左侧栏：企业详细信息和趋势图（仅在查询后显示）
    with left_col:
        # 显示所选股票和年份的企业信息
        if (selected_stock and selected_year) and (search_button or st.session_state.get('search_triggered', False)):
            # 标记查询已触发，确保页面刷新后结果仍然显示
            st.session_state.search_triggered = True
            
            # 验证股票代码是否存在
            if selected_stock not in stock_codes:
                st.error(f'未找到股票代码为{selected_stock}的企业数据，请检查输入')
            else:
                # 获取该股票代码的所有数据
                stock_data = df[df['股票代码'] == selected_stock]
            
                # 获取企业名称（取第一个出现的企业名称）
                if len(stock_data) > 0:
                    company_name = stock_data['企业名称'].values[0]
                    st.subheader(f'{company_name} ({selected_stock}) 数字化转型指数')
                else:
                    st.subheader(f'{selected_stock} 数字化转型指数')
                    company_name = selected_stock
                    
                st.write(f'查询年份: {selected_year}')
                
                # 获取该年份的数据
                year_data = df[(df['股票代码'] == selected_stock) & (df['年份'] == selected_year)]
                
                if len(year_data) > 0:
                    # 获取该年份的数字化转型指数
                    current_index = year_data['数字化转型指数'].values[0]
                    st.metric(label='数字化转型指数', value=round(current_index, 4))
                else:
                    st.warning(f'未找到{company_name}在{selected_year}年的数字化转型指数数据')
                    current_index = None
                
                # 获取该企业所有年份的数据
                company_data = df[df['股票代码'] == selected_stock].sort_values('年份')
                
                # 绘制折线图
                if len(company_data) > 0:
                    st.subheader(f'{company_name} 历年数字化转型指数趋势')
                    fig = px.line(company_data, x='年份', y='数字化转型指数', 
                                 title=f'{company_name} ({selected_stock}) 数字化转型指数趋势',
                                 markers=True, 
                                 labels={'年份': '年份', '数字化转型指数': '数字化转型指数'})
                    
                    # 突出显示所选年份的数据点（如果存在）
                    if current_index is not None:
                        fig.add_scatter(x=[selected_year], y=[current_index], 
                                       mode='markers', 
                                       marker=dict(size=10, color='red'),
                                       name='所选年份')
                    
                    st.plotly_chart(fig, width='stretch')
                    
                    # 显示详细数据表格
                    st.subheader('详细数据')
                    st.dataframe(company_data[['年份', '数字化转型指数']].reset_index(drop=True))
                else:
                    st.warning(f'未找到{company_name}的任何数字化转型指数数据')
        else:
            st.info('请输入股票代码并选择年份，然后点击查询按钮查看企业数字化转型指数信息')
    
    # 右侧栏：数据概要、分布图和统计信息（始终显示）
    with right_col:
        # 企业数字化转型指数排行（第一行）
        st.subheader('企业数字化转型指数排行')
        # 让用户选择查看哪个年份的排行
        rank_year = st.selectbox('选择年份查看排行', years, index=len(years)-1, key='rank_year')
        
        # 获取所选年份的数据并按指数降序排序
        rank_data = df[df['年份'] == rank_year].sort_values('数字化转型指数', ascending=False)[['企业名称', '股票代码', '数字化转型指数']].head(20)
        
        # 添加排名列
        rank_data['排名'] = range(1, len(rank_data)+1)
        
        # 重新排列列的顺序
        rank_data = rank_data[['排名', '企业名称', '股票代码', '数字化转型指数']]
        
        # 显示排行表格
        st.dataframe(rank_data.set_index('排名'), width='stretch')
        
        # 数据概要（第二行）
        st.subheader('数据概要')
        total_companies = df['股票代码'].nunique()
        total_years = len(years)
        index_min = df['数字化转型指数'].min()
        index_max = df['数字化转型指数'].max()
        index_avg = df['数字化转型指数'].mean()
        
        st.metric(label='总企业数', value=total_companies)
        st.metric(label='年份范围', value=f'{years[0]}-{years[-1]}')
        st.metric(label='指数最小值', value=round(index_min, 4))
        st.metric(label='指数最大值', value=round(index_max, 4))
        st.metric(label='指数平均值', value=round(index_avg, 4))
        
        # 数字化转型指数分布图
        st.subheader('数字化转型指数分布')
        fig_dist = px.histogram(df, x='数字化转型指数', 
                              title='数字化转型指数分布直方图',
                              labels={'数字化转型指数': '数字化转型指数', 'count': '企业数量'})
        fig_dist.update_layout(bargap=0.1)
        st.plotly_chart(fig_dist, width='stretch')
        
        # 数字化转型指数分布折线图（密度图）
        st.subheader('数字化转型指数分布折线图')
        fig_density = px.histogram(df, x='数字化转型指数', 
                                title='数字化转型指数分布密度曲线',
                                labels={'数字化转型指数': '数字化转型指数', 'count': '频率'}, 
                                marginal="rug",  # 添加边际地毯图
                                opacity=0.6,  # 直方图透明度
                                histnorm='probability density')  # 归一化为概率密度
        st.plotly_chart(fig_density, width='stretch')
        
        # 数字化转型指数趋势折线图（按年份的平均值）
        st.subheader('数字化转型指数趋势')
        # 计算每年的平均值
        yearly_avg = df.groupby('年份')['数字化转型指数'].mean().reset_index()
        fig_trend = px.line(yearly_avg, x='年份', y='数字化转型指数', 
                           title='历年数字化转型指数平均趋势',
                           markers=True, 
                           labels={'年份': '年份', '数字化转型指数': '平均数字化转型指数'})
        st.plotly_chart(fig_trend, width='stretch')
        
        # 数字化转型指数热点图
        st.subheader('数字化转型指数热点图')
        # 获取平均指数最高的前20家企业，以便热力图更易读
        top_companies = df.groupby('股票代码')['数字化转型指数'].mean().nlargest(20).index.tolist()
        heatmap_data = df[df['股票代码'].isin(top_companies)]
        
        # 准备热力图数据
        heatmap_pivot = heatmap_data.pivot(index='股票代码', columns='年份', values='数字化转型指数')
        
        # 创建热力图
        fig_heatmap = go.Figure(data=go.Heatmap(
            z=heatmap_pivot.values,
            x=heatmap_pivot.columns,
            y=heatmap_pivot.index,
            colorscale='Viridis',
            colorbar=dict(title='数字化转型指数'),
            hoverongaps=False
        ))
        
        fig_heatmap.update_layout(
            title='企业数字化转型指数热点图（前20家企业）',
            xaxis_title='年份',
            yaxis_title='股票代码',
            xaxis=dict(tickmode='array', tickvals=heatmap_pivot.columns),
            yaxis=dict(tickmode='array', tickvals=heatmap_pivot.index)
        )
        
        st.plotly_chart(fig_heatmap, width='stretch')
        
        # 企业数字化转型指数对比折线图
        st.subheader('企业数字化转型指数对比折线图')
        # 获取排名前5的企业
        top_5_companies = df.groupby('股票代码')['数字化转型指数'].mean().nlargest(5).index.tolist()
        line_data = df[df['股票代码'].isin(top_5_companies)]
        
        fig_comparison = px.line(line_data, x='年份', y='数字化转型指数', color='股票代码',
                                title='前5家企业数字化转型指数趋势对比',
                                labels={'年份': '年份', '数字化转型指数': '数字化转型指数', '股票代码': '企业股票代码'},
                                markers=True)
        st.plotly_chart(fig_comparison, width='stretch')
        
        # 数字化转型指数散点图
        st.subheader('数字化转型指数散点图')
        # 选择最近年份的数据
        latest_year = years[-1]
        scatter_data = df[df['年份'] == latest_year]
        
        fig_scatter = px.scatter(scatter_data, x='股票代码', y='数字化转型指数',
                                title=f'{latest_year}年企业数字化转型指数分布',
                                labels={'股票代码': '股票代码', '数字化转型指数': '数字化转型指数'},
                                hover_data=['企业名称'])
        
        # 突出显示排名前10的企业
        top_10_in_year = scatter_data.nlargest(10, '数字化转型指数')
        fig_scatter.add_scatter(x=top_10_in_year['股票代码'], y=top_10_in_year['数字化转型指数'],
                              mode='markers',
                              marker=dict(size=10, color='red'),
                              name='前10名企业',
                              hovertext=top_10_in_year['企业名称'])
        
        st.plotly_chart(fig_scatter, width='stretch')
        
        # 数字化转型指数详细统计
        st.subheader('指数详细统计')
        index_stats = df['数字化转型指数'].describe()
        
        # 创建统计信息表格
        stats_df = pd.DataFrame({
            '统计指标': ['样本数量', '平均值', '标准差', '最小值', '25%分位数', '中位数', '75%分位数', '最大值'],
            '数值': [
                int(index_stats['count']),
                round(index_stats['mean'], 4),
                round(index_stats['std'], 4),
                round(index_stats['min'], 4),
                round(index_stats['25%'], 4),
                round(index_stats['50%'], 4),
                round(index_stats['75%'], 4),
                round(index_stats['max'], 4)
            ]
        })
        
        st.dataframe(stats_df.set_index('统计指标'), width='stretch')
        
        # 数字化转型指数蜘蛛图
        st.subheader('数字化转型指数蜘蛛图')
        # 选择最近的6个年份，作为蜘蛛图的维度
        recent_years = years[-6:]
        spider_data = df[df['年份'].isin(recent_years)].groupby('年份')['数字化转型指数'].mean().reset_index()
        
        # 准备蜘蛛图数据
        categories = spider_data['年份'].tolist()
        values = spider_data['数字化转型指数'].tolist()
        
        # 确保数据是环形的，以便蜘蛛图闭合
        categories += [categories[0]]
        values += [values[0]]
        
        fig_spider = go.Figure(data=[go.Scatterpolar(
            r=values,
            theta=categories,
            fill='toself',
            name='平均数字化转型指数'
        )])
        
        fig_spider.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[min(values) * 0.9, max(values) * 1.1],
                    title='平均数字化转型指数'
                )),
            title='历年数字化转型指数平均水平（最近6年）',
            showlegend=True
        )
        
        st.plotly_chart(fig_spider, width='stretch')
        
except Exception as e:
    st.error(f'读取数据时发生错误: {e}')
    st.write('请确保Excel文件路径正确且格式符合要求。')