import csv
import sqlite3  # 컴퓨터에 별도 설치나 서버 전원을 켤 필요가 없는 내장 데이터베이스입니다.


class SQLiteHelper:
    '''
    SQLite 데이터베이스 연결 및 테이블 생성, 데이터 삽입을 도와주는 헬퍼 클래스
    '''
    def __init__(self, db_name="mars_db.sqlite"):
        self.db_name = db_name
        self.conn = None

    def connect(self):
        '''
        데이터베이스 파일에 연결하고, 저장 보관함(테이블)이 없으면 자동으로 만듭니다.
        '''
        try:
            # 프로젝트 폴더 내에 'mars_db.sqlite' 파일 상자를 자동으로 생성 및 연결합니다.
            self.conn = sqlite3.connect(self.db_name)
            
            # 구버전 파이썬/sqlite3에서도 오류가 나지 않도록 전통적인 방식으로 실행합니다.
            cursor = self.conn.cursor()
            # 화성 날씨 데이터를 저장할 표(Table)가 없으면 자동으로 만듭니다.
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS mars_weather (
                    weather_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mars_date TEXT NOT NULL,
                    temp INTEGER,
                    storm INTEGER
                )
            """)
            cursor.close()
            self.conn.commit()
        except Exception as e:
            print(f'❌ DB 연결 및 자동 상자 생성 실패: {e}')

    def execute_insert(self, query, params):
        '''
        데이터를 표(Table)에 한 줄씩 안전하게 삽입(INSERT)합니다.
        '''
        if not self.conn:
            self.connect()
        try:
            cursor = self.conn.cursor()
            # 기존 MySQL용 문법인 %s를 SQLite용 문법인 ? 기호로 변환합니다.
            sqlite_query = query.replace("%s", "?")
            cursor.execute(sqlite_query, params)
            cursor.close()  # 사용이 끝난 커서는 안전하게 닫아줍니다 (오류 방지 치트키)
            self.conn.commit()
        except Exception as e:
            print(f'❌ 쿼리 실행 오류: {e}')

    def close(self):
        '''
        데이터베이스 연결을 안전하게 종료합니다.
        '''
        if self.conn:
            self.conn.close()


class MarsWeatherManager:
    '''
    화성 날씨 CSV 데이터를 읽어서 파싱한 뒤, DB에 입력하는 클래스
    '''
    def __init__(self, db_helper):
        self.db_helper = db_helper

    def insert_csv_to_db(self, csv_file_path):
        '''
        CSV 파일을 한 줄씩 읽어서 mars_weather 테이블에 데이터를 집어넣습니다.
        '''
        query = '''
            INSERT INTO mars_weather (mars_date, temp, storm)
            VALUES (%s, %s, %s)
        '''
        try:
            with open(csv_file_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader)  # CSV 파일의 맨 위 제목줄(헤더)은 건너뜁니다.

                success_count = 0
                print('🚀 화성 날씨 데이터를 SQLite에 입력하는 중입니다...')

                for row in reader:
                    mars_date = row[1]               # 날짜 데이터 추출
                    temp = int(round(float(row[2]))) # 소수점 날씨 정보를 반올림 후 정수로 변환
                    storm = int(row[3])              # 폭풍 여부 데이터 추출

                    # 헬퍼를 이용해 데이터베이스에 한 줄씩 쏙쏙 저장합니다.
                    self.db_helper.execute_insert(query, (mars_date, temp, storm))
                    success_count += 1

                print(f'💾 데이터 입력 완료! 총 {success_count}개의 기록이 저장되었습니다.')

        except FileNotFoundError:
            print(f'❌ 에러: {csv_file_path} 파일을 찾을 수 없습니다.')
        except Exception as e:
            print(f'❌ 처리 중 오류 발생: {e}')


def main():
    # 귀찮은 로그인, 비밀번호 설정, 서버 전원 켜기 없이 즉시 실행됩니다!
    db_helper = SQLiteHelper()
    manager = MarsWeatherManager(db_helper)
    
    # 화성 날씨 CSV 파일 데이터를 데이터베이스에 입력하도록 지시합니다.
    manager.insert_csv_to_db('mars_weathers_data.CSV')
    db_helper.close()


if __name__ == '__main__':
    main()