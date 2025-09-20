@app.route("/newdiseaseschatbot", methods=["GET", "POST"])
def newdiseaseschatbot():
    if request.method == "POST":
        if request.is_json:
            data = request.get_json()
            user_input = data.get("disease", "")
            answer = llm.invoke(f"Give a detailed answer on effects, solutions, and causes of {user_input} like a doctor explaining this to the victim.")
            return jsonify({"answer": answer})
        else:
            return jsonify({"error": "Request must be JSON"}), 415

    return render_template("newdiseaseschatbot.html")