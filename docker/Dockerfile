FROM jenkins/jenkins:lts

USER root

# 换 Debian 国内源可选（如果 apt 慢再加，不加也能装）
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        python3 \
        python3-pip \
        python3-venv \
        git \
        curl && \
    rm -rf /var/lib/apt/lists/*

# 设置容器时区为北京时间
ENV TZ=Asia/Shanghai
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# 切回 jenkins 用户运行
USER jenkins