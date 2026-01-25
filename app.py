from flask import Flask, render_template, jsonify, request
app = Flask(__name__)

import requests
from bs4 import BeautifulSoup

from bson.objectid import ObjectId

from pymongo import MongoClient
client = MongoClient('mongodb://test:test@52.79.109.78', 27017)
db = client.dbjungle

@app.route('/')
def home():
   return render_template('index.html')


@app.route('/memo', methods=['GET'])
def read_memos():
   all_memos = list(db.memos.find({}).sort('like', -1 ))

   for memo in all_memos:
      memo['id'] = str(memo['_id'])
      del memo['_id']

   return jsonify({'result':'success', 'memos': all_memos})


@app.route('/memo', methods=['POST'])
def post_memo():
   title_receive = request.form['title_give']
   text_receive = request.form['text_give']

   memo = {'title': title_receive, 'text': text_receive, 'like' : 0 }
   db.memos.insert_one(memo)

   return jsonify({'result': 'success'})


@app.route('/memo/update', methods=['POST'])
def update_memo():
   id_receive = request.form['id_give']
   title_receive = request.form['title_give']
   text_receive = request.form['text_give']

   db.memos.update_one({'_id': ObjectId(id_receive)}, 
                        {'$set' : {'title': title_receive, 'text': text_receive}})

   return jsonify({'result': 'success'})


@app.route('/memo/like', methods=['POST'])
def like_memo():
   id_receive = request.form['id_give']
   
   memo = db.memos.find_one({'_id': ObjectId(id_receive)})
   new_likes = memo['like'] + 1
   result = db.memos.update_one({'_id': ObjectId(id_receive)}, {'$set': {'like': new_likes}})

   if result.modified_count == 1:
         return jsonify({'result': 'success'})
   else:
         return jsonify({'result': 'failure'})
   

@app.route('/memo/delete', methods=['POST'])
def delete_memo():
   id_receive = request.form['id_give']
   db.memos.delete_one({'_id': ObjectId(id_receive) })

   return jsonify({'result': 'success'})


if __name__ == '__main__':
   app.run('0.0.0.0',port=5000,debug=True)