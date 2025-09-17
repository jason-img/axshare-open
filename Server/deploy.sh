# 生成requirements.txt
#pip3 install pipreqs
#pipreqs ./ --encoding=utf8  --force

# 安装依赖
pip3 install -r requirements.txt --break-system-packages

# 手动创建数据库

# 初始化数据
aerich init -t "config.TORTOISE_ORM"
aerich init-db

# ----以下为版本更新----

# ORM迁移
aerich migrate
aerich upgrade

# 更新代码
sudo supervisorctl stop axshare

git checkout dev
git pull

sudo cp ./supervisor.conf /etc/supervisor/conf.d/axshare.conf
sudo supervisorctl update
sudo supervisorctl start axshare

sudo cp ./nginx.conf /etc/nginx/conf.d/axshare.conf
sudo nginx -s reload