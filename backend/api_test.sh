#!/bin/bash

# ValueGuard API 手工测试脚本
# 使用 curl 命令测试所有API接口

# 配置
BASE_URL="http://localhost:8001"
echo "🚀 ValueGuard API 测试"
echo "📍 服务器地址: $BASE_URL"
echo "⏰ 测试时间: $(date)"
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 测试函数
test_endpoint() {
    local method=$1
    local endpoint=$2
    local description=$3

    echo -e "${BLUE}🧪 测试: $description${NC}"
    echo -e "📡 $method $BASE_URL$endpoint"

    response=$(curl -s -w "\nHTTP_STATUS:%{http_code}\nTIME_TOTAL:%{time_total}" \
        -X "$method" \
        -H "Content-Type: application/json" \
        -H "Accept: application/json" \
        "$BASE_URL$endpoint" 2>/dev/null)

    # 解析响应
    http_status=$(echo "$response" | grep "HTTP_STATUS:" | cut -d: -f2)
    time_total=$(echo "$response" | grep "TIME_TOTAL:" | cut -d: -f2)
    body=$(echo "$response" | sed '/HTTP_STATUS:/d' | sed '/TIME_TOTAL:/d')

    if [ "$http_status" = "200" ]; then
        echo -e "${GREEN}✅ 状态码: $http_status${NC}"
    else
        echo -e "${RED}❌ 状态码: $http_status${NC}"
    fi

    echo -e "📝 响应时间: ${time_total}秒"
    echo -e "📊 响应内容:"
    echo "$body" | python -m json.tool 2>/dev/null || echo "$body"
    echo -e "${YELLOW}═══════════════════════════════════════════════════════════════${NC}"
    echo ""
}

# 开始测试
echo -e "${YELLOW}═══════════════════════════════════════════════════════════════${NC}"

# 1. 根路径健康检查
test_endpoint "GET" "/" "根路径健康检查"

# 2. 详细健康检查
test_endpoint "GET" "/health" "详细健康检查"

# 3. 无效端点测试
echo -e "${BLUE}🧪 测试: 无效端点${NC}"
echo -e "📡 GET $BASE_URL/nonexistent"
response=$(curl -s -w "\nHTTP_STATUS:%{http_code}\nTIME_TOTAL:%{time_total}" \
    -X "GET" \
    -H "Content-Type: application/json" \
    "$BASE_URL/nonexistent" 2>/dev/null)

http_status=$(echo "$response" | grep "HTTP_STATUS:" | cut -d: -f2)
time_total=$(echo "$response" | grep "TIME_TOTAL:" | cut -d: -f2)
body=$(echo "$response" | sed '/HTTP_STATUS:/d' | sed '/TIME_TOTAL:/d')

if [ "$http_status" = "404" ]; then
    echo -e "${GREEN}✅ 状态码: $http_status (预期)${NC}"
else
    echo -e "${RED}❌ 状态码: $http_status (预期404)${NC}"
fi

echo -e "📝 响应时间: ${time_total}秒"
echo -e "📊 响应内容:"
echo "$body" | python -m json.tool 2>/dev/null || echo "$body"

# 4. CORS预检请求测试
echo -e "${BLUE}🧪 测试: CORS预检请求${NC}"
echo -e "📡 OPTIONS $BASE_URL/"
response=$(curl -s -w "\nHTTP_STATUS:%{http_code}\nTIME_TOTAL:%{time_total}" \
    -X "OPTIONS" \
    -H "Origin: http://localhost:3000" \
    -H "Access-Control-Request-Method: POST" \
    -H "Access-Control-Request-Headers: Content-Type, Authorization" \
    "$BASE_URL/" 2>/dev/null)

http_status=$(echo "$response" | grep "HTTP_STATUS:" | cut -d: -f2)
time_total=$(echo "$response" | grep "TIME_TOTAL:" | cut -d: -f2)

echo -e "📝 状态码: $http_status"
echo -e "📝 响应时间: ${time_total}秒"

echo -e "📊 CORS头部:"
curl -s -X "OPTIONS" \
    -H "Origin: http://localhost:3000" \
    -H "Access-Control-Request-Method: POST" \
    -H "Access-Control-Request-Headers: Content-Type, Authorization" \
    -I "$BASE_URL/" 2>/dev/null | grep -i "access-control" || echo "无CORS头部"

echo -e "${YELLOW}═══════════════════════════════════════════════════════════════${NC}"

# 5. API文档检查 (只检查是否可访问)
echo -e "${BLUE}🧪 测试: API文档可访问性${NC}"
echo -e "📡 GET $BASE_URL/docs"
if curl -s -f "$BASE_URL/docs" >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Swagger UI 文档可访问${NC}"
else
    echo -e "${RED}❌ Swagger UI 文档不可访问${NC}"
fi

echo -e "📡 GET $BASE_URL/redoc"
if curl -s -f "$BASE_URL/redoc" >/dev/null 2>&1; then
    echo -e "${GREEN}✅ ReDoc 文档可访问${NC}"
else
    echo -e "${RED}❌ ReDoc 文档不可访问${NC}"
fi

echo ""

# 6. 服务器信息总结
echo -e "${BLUE}📊 服务器配置总结${NC}"
echo -e "📍 服务器地址: $BASE_URL"
echo -e "🔧 调试模式: $(curl -s $BASE_URL/ | python -c "import sys, json; data=json.load(sys.stdin); print(data.get('debug', 'Unknown'))" 2>/dev/null || echo 'Unknown')"
echo -e "📦 应用版本: $(curl -s $BASE_URL/ | python -c "import sys, json; data=json.load(sys.stdin); print(data.get('version', 'Unknown'))" 2>/dev/null || echo 'Unknown')"
echo -e "🗄️  数据库状态: $(curl -s $BASE_URL/health | python -c "import sys, json; data=json.load(sys.stdin); print(data.get('database_connected', 'Unknown'))" 2>/dev/null || echo 'Unknown')"

echo ""
echo -e "${GREEN}🎉 API测试完成！${NC}"
echo -e "${YELLOW}💡 提示: 使用浏览器访问 $BASE_URL/docs 查看完整的API文档${NC}"