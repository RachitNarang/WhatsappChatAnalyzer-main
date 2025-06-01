import numpy as np
import streamlit as st
import preprocessor, helper
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

# Title
st.sidebar.title("Whatsapp Chat Analyzer")

# File uploader for multiple files
uploaded_files = st.sidebar.file_uploader("Choose files", accept_multiple_files=True)

if uploaded_files:
    dfs = []
    for uploaded_file in uploaded_files:
        bytes_data = uploaded_file.getvalue()
        data = bytes_data.decode("utf-8", errors="ignore")
        df = preprocessor.preprocess(data)
        
        if not df.empty:
            df['source_file'] = uploaded_file.name  # ✅ Add source_file column
            dfs.append(df)

    if dfs:
        # Combine all DataFrames into one
        combined_df = pd.concat(dfs, ignore_index=True)
        st.dataframe(combined_df)

        # User list for analysis
        user_list = combined_df['user'].unique().tolist()
        user_list.sort()
        user_list.insert(0, "Overall")

        selected_user = st.sidebar.selectbox("Show analysis with respect to", user_list)

        if st.sidebar.button("Show Analysis"):
            # 🟢 Fetch stats using combined data
            num_messages, words, num_media_messages, num_links = helper.fetch_stats(selected_user, combined_df)
            
            st.title("Top Statistics")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.header("Total Messages")
                st.title(num_messages)
            with col2:
                st.header("Total Words")
                st.title(words)
            with col3:
                st.header("Media Shared")
                st.title(num_media_messages)
            with col4:
                st.header("Links Shared")
                st.title(num_links)

            # ✅ Monthly timeline
            st.title("Monthly Timeline")
            timeline = helper.monthly_timeline(selected_user, combined_df)
            if not timeline.empty:
                fig, ax = plt.subplots()
                ax.plot(timeline['time'], timeline['message'], color='green')
                plt.xticks(rotation='vertical')
                st.pyplot(fig)

            # ✅ Daily timeline
            st.title("Daily Timeline")
            daily_timeline = helper.daily_timeline(selected_user, combined_df)
            if not daily_timeline.empty:
                fig, ax = plt.subplots()
                ax.plot(daily_timeline['only_date'], daily_timeline['message'], color='black')
                plt.xticks(rotation='vertical')
                st.pyplot(fig)

            # ✅ Activity map
            st.title('Activity Map')
            col1, col2 = st.columns(2)

            with col1:
                st.header("Most busy day")
                busy_day = helper.week_activity_map(selected_user, combined_df)
                if not busy_day.empty:
                    fig, ax = plt.subplots()
                    ax.bar(busy_day.index, busy_day.values, color='purple')
                    plt.xticks(rotation='vertical')
                    st.pyplot(fig)

            with col2:
                st.header("Most busy month")
                busy_month = helper.month_activity_map(selected_user, combined_df)
                if not busy_month.empty:
                    fig, ax = plt.subplots()
                    ax.bar(busy_month.index, busy_month.values, color='orange')
                    plt.xticks(rotation='vertical')
                    st.pyplot(fig)

            # ✅ Weekly activity heatmap
            st.title("Weekly Activity Map")
            user_heatmap = helper.activity_heatmap(selected_user, combined_df)
            if not user_heatmap.empty:
                fig, ax = plt.subplots()
                sns.heatmap(user_heatmap, ax=ax)
                st.pyplot(fig)
            else:
                st.warning("No activity data available to generate a heatmap.")

            # ✅ Busiest users (Group level)
            if selected_user == 'Overall':
                st.title('Most Busy Users (Per File)')

    # ✅ Loop through each file and show busy users separately
    for uploaded_file in uploaded_files:
        file_name = uploaded_file.name
        file_df = combined_df[combined_df['source_file'] == file_name]  # ✅ Fix reference to combined_df

        st.subheader(f"📄 {file_name}")
        x, new_df = helper.most_busy_users(file_df)

        col1, col2 = st.columns(2)
        with col1:
            fig, ax = plt.subplots()
            ax.bar(x.index, x.values, color='blue')
            plt.xticks(rotation='vertical')
            st.pyplot(fig)
        with col2:
            st.dataframe(new_df)

    # ✅ Overall most busy users across all files
    st.title('Overall Top 10 Busy Users')
    overall_x, overall_df = helper.most_busy_users(combined_df)  # ✅ Fix reference to combined_df

    col1, col2 = st.columns(2)
    with col1:
        fig, ax = plt.subplots()
        ax.bar(overall_x.index, overall_x.values, color='red')
        plt.xticks(rotation='vertical')
        st.pyplot(fig)
    with col2:
        st.dataframe(overall_df)

    # ✅ Wordcloud
    st.title("Wordcloud")
    df_wc = helper.create_wordcloud(selected_user, combined_df)
    if df_wc is not None:
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.imshow(df_wc, interpolation="bilinear")
        ax.axis("off")
        st.pyplot(fig)
    else:
        st.warning("⚠️ No words found to generate WordCloud.")

    # ✅ Most common words
    st.title('Most Common Words')
    most_common_df = helper.most_common_words(selected_user, combined_df)
    if not most_common_df.empty:
        fig, ax = plt.subplots()
        ax.barh(most_common_df[0], most_common_df[1])
        plt.xticks(rotation='vertical')
        st.pyplot(fig)

    # ✅ Emoji analysis
    # emoji_df = helper.emoji_helper(selected_user, combined_df)
    # if not emoji_df.empty:
    #     st.title("Emoji Analysis")
    #     col1, col2 = st.columns(2)
    #     with col1:
    #         st.dataframe(emoji_df)
    #     with col2:
    #         fig, ax = plt.subplots()
    #         ax.pie(emoji_df[1].head(), labels=emoji_df[0].head(), autopct="%0.2f")
    #         st.pyplot(fig)
    # else:
    #     st.warning("⚠️ No emoji data available.")
