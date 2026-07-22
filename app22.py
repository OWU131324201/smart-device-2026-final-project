import streamlit as st
import pandas as pd
from datetime import date
from google import genai

#背景色
st.markdown("""
<style>
.stApp {
    background-color: #f8ffe5;
}

/* アプリ全体の文字色 */
.stApp {
    color: #594436;
}

/* ボタン */
.stButton > button {
    background-color: #c6d39e;
    color: #594436;
    border: none;
    border-radius: 20px;
    height: 50px;
    padding: 0px 20px;
    font-size: 17px;
    font-weight: 700;
    transition: 0.2s;
}

/* マウスを乗せたとき */
.stButton > button:hover {
    background-color: #b7c788;
    color: #594436;
}

/* 押したとき */
.stButton > button:active {
    background-color: #a8ba78;
}


/* ===== 入力欄 ===== */
.stTextInput input,
.stNumberInput input,
.stDateInput input {
    background-color: white;
    color: #594436;
}

/* ラベル（日付・カテゴリ・品目・金額） */
label {
    color: #594436 !important;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)


st.set_page_config(
    page_title="かんたん家計簿",
    page_icon="🏠",
    layout="wide"
)

st.title("🏠 かんたん家計簿")
st.markdown("<br>", unsafe_allow_html=True)

api_key = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=api_key)


# 1. データの保存場所を初期化
if "expenses" not in st.session_state:
    st.session_state.expenses = []

if st.session_state.expenses:
    df = pd.DataFrame(st.session_state.expenses)

left, right = st.columns([1.2, 1], gap="large")

with left:
    # 2. 入力エリア
    st.subheader("支出を入力")
    col1, col2 = st.columns(2)
    with col1:
        expense_date = st.date_input("日付", date.today())
        category = st.selectbox("カテゴリ", ["🍽️ 食費", "🚃 交通費", "🧻 日用品", "🤝 交際費", "🎮 趣味・娯楽", "🏠 固定費", "📦 その他"])
        if category == "📦 その他":
            other_category = st.text_input("カテゴリ名を入力")
        else:
            other_category = ""
    with col2:
        item = st.text_input("品目（例：お弁当、電車代など）")
        amount = st.number_input("金額 (円)", min_value=0, step=50)

    if st.button("記録する"):
        if item and amount > 0:
            # その他なら入力されたカテゴリ名を使用、未入力なら「その他」とする
            final_category = other_category if category == "📦 その他" and other_category else category
            new_data = {
                "日付": expense_date,
                "カテゴリ": final_category, # 修正: final_categoryを使用するように変更
                "品目": item,
                "金額": amount
            }
            st.session_state.expenses.append(new_data)
            st.rerun()
        else:
            st.error("品目と金額（1円以上）を入力してください。")

    st.divider()

    # 記録履歴表示
    st.markdown("##### 📝 記録履歴")
    if st.session_state.expenses:
        st.dataframe(df.sort_values("日付", ascending=True), use_container_width=True)

        if st.button("全ての履歴をリセット"):
            st.session_state.expenses = []
            st.rerun()
    else:
        st.info("まだ記録がありません。")

with right:
    st.subheader("家計の集計")

# 合計金額を計算して強調表示
    st.markdown("##### 💰 合計支出")
    if st.session_state.expenses:
        total = df["金額"].sum()
        st.markdown(
            f"""
            <div style="display:flex; align-items:center;">
                <span style="font-size:30px; font-weight:bold; color:#2E8B57;">
                    {total:,} 円
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.info("まだ記録がありません。")
    st.markdown("<br>", unsafe_allow_html=True)


    #カテゴリごとの合計金額
    st.markdown("##### 📊 カテゴリ別支出")

    if st.session_state.expenses:
        category_total = (
            df.groupby("カテゴリ")["金額"]
            .sum()
            .reset_index()
        )

        category_total.columns = ["カテゴリ", "合計支出"]
        category_total["合計支出"] = category_total["合計支出"].map(
            lambda x: f"{x:,} 円"
        )

        st.table(category_total)
    else:
        st.info("まだ記録がありません。")

    st.divider()

    #AI
    st.markdown("##### 🤖 AI分析")

    if st.session_state.expenses:

        if st.button("AI分析"):

            text = df.to_string(index=False)

            prompt = f"""
以下は家計簿です。

{text}

この家計簿を分析してください。

・支出の特徴
・使いすぎのカテゴリ
・節約できそうな点
・最後に100文字程度でアドバイス　タイトルはアドバイス

日本語でお願いします。
"""

            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash",
                    contents=prompt
                )

                st.write(response.text)

            except Exception:
                st.error("現在AIサーバーが混雑しています。時間をおいてもう一度お試しください。")

    else:
        st.info("家計を記録すると分析できます。")





# 2. 入力エリア
# st.subheader("収支を入力")
# col1, col2 = st.columns(2)
# with col1:
#     expense_date = st.date_input("日付", date.today())
#     category = st.selectbox("カテゴリ", ["🍽️ 食費", "🚃 交通費", "🧻 日用品", "🤝 交際費", "🎮 趣味・娯楽", "🏠 固定費", "📦 その他"])
#     # フォームの外に出したことで、選択した瞬間に以下の処理が走るようになります
#     if category == "📦 その他":
#         other_category = st.text_input("カテゴリ名を入力")
#     else:
#         other_category = ""
# with col2:
#     item = st.text_input("品目（例：お弁当、電車代など）")
#     amount = st.number_input("金額 (円)", min_value=0, step=50)

# if st.button("記録する"):
#     if item and amount > 0:
#         # その他なら入力されたカテゴリ名を使用、未入力なら「その他」とする
#         final_category = other_category if category == "📦 その他" and other_category else category
#         # 新しいデータを辞書形式で作る
#         new_data = {
#             "日付": expense_date,
#             "カテゴリ": final_category, # 修正: final_categoryを使用するように変更
#             "品目": item,
#             "金額": amount
#         }
#         # session_stateのリストに追加
#         st.session_state.expenses.append(new_data)
#         # フォームの clear_on_submit の代わりに再描画して入力をリセットする
#         st.rerun()
#     else:
#         st.error("品目と金額（1円以上）を入力してください。")

# 3. 履歴の表示と集計

# st.subheader("家計の集計")

# if st.session_state.expenses:
#     # データをDataFrameに変換して見やすくする
#     df = pd.DataFrame(st.session_state.expenses)
    
#     # 合計金額を計算して強調表示
#     total = df["金額"].sum()
#     st.markdown(
#         f"""
#         <div style="display: flex; align-items: center; gap: 15px;">
#             <span style="font-size: 20px; font-weight: bold;">
#                 💰 合計支出
#             </span>
#             <span style="font-size: 30px; font-weight: bold; color: #2E8B57;">
#                 {total:,} 円
#             </span>
#         </div>
#         """,
#         unsafe_allow_html=True
#     )
#     st.markdown("<br>", unsafe_allow_html=True)


#     #カテゴリごとの合計金額
#     category_total = (
#         df.groupby("カテゴリ")["金額"]
#         .sum()
#         .reset_index()
#     )

#     category_total.columns = ["カテゴリ", "合計支出"]

#     category_total["合計支出"] = category_total["合計支出"].map(lambda x: f"{x:,} 円")

#     st.markdown("##### 📊 カテゴリ別支出")
#     st.table(category_total)

#     st.markdown("<br>", unsafe_allow_html=True)

#     # 記録履歴表示
#     st.markdown("##### 📝 記録履歴")
#     st.dataframe(df.sort_values("日付", ascending=True), use_container_width=True)

#     if st.button("全ての履歴をリセット"):
#         st.session_state.expenses = []
#         st.rerun()
# else:
#     st.info("まだ記録がありません。上のフォームから入力してください。")

    


# #AI
# st.markdown("<br>", unsafe_allow_html=True)
# if st.button("AI分析"):
#     if not st.session_state.expenses:
#         st.warning("まずは家計簿を登録してください")
#     else:
#         text = df.to_string(index=False)

#     prompt = f"""
# 以下は家計簿です。

# {text}

# この家計簿を分析してください。

# ・支出の特徴
# ・使いすぎのカテゴリ
# ・節約できそうな点
# ・最後に100文字程度でアドバイス

# 日本語でお願いします。
# """
#     try:
#         response = client.models.generate_content(
#         model="gemini-3.5-flash",
#         contents=prompt
#         )

#         st.subheader("🤖 AIアドバイス")
#         st.write(response.text)

#     except Exception as e:
#         st.error("現在AIサーバーが混雑しています。時間をおいてもう一度お試しください。")