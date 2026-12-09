FROM python:3.12-slim

WORKDIR /user/

COPY user.py . 
     
COPY requirements.txt /user/dependencies/     
     
RUN pip install --no-cache-dir -r /user/dependencies/requirements.txt

CMD [ "python", "user.py" ]
