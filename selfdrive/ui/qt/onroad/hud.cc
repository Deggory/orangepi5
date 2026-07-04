#include "selfdrive/ui/qt/onroad/hud.h"

#include <algorithm>
#include <cmath>

#include <QStringList>

#include "selfdrive/ui/qt/util.h"

constexpr int SET_SPEED_NA = 255;

HudRenderer::HudRenderer() {}

void HudRenderer::updateState(const UIState &s) {
  is_metric = s.scene.is_metric;
  status = s.status;

  const SubMaster &sm = *(s.sm);
  if (sm.rcv_frame("carState") < s.scene.started_frame) {
    is_cruise_set = false;
    set_speed = SET_SPEED_NA;
    speed = 0.0;
    return;
  }

  const auto &controls_state = sm["controlsState"].getControlsState();
  const auto &car_state = sm["carState"].getCarState();
  if (sm.rcv_frame("modelV2") > 0) {
    const auto &model = sm["modelV2"].getModelV2();
    model_execution_ms = model.getModelExecutionTime() * 1000.0f;
    rknn_preprocess_ms = model.getRknnPreprocessExecutionTime() * 1000.0f;
    rknn_vision_ms = model.getRknnVisionExecutionTime() * 1000.0f;
    rknn_policy_ms = model.getRknnPolicyExecutionTime() * 1000.0f;
    model_timing_seen = true;
  }

  // Handle older routes where vCruiseCluster is not set
  set_speed = car_state.getVCruiseCluster() == 0.0 ? controls_state.getVCruiseDEPRECATED() : car_state.getVCruiseCluster();
  is_cruise_set = set_speed > 0 && set_speed != SET_SPEED_NA;
  is_cruise_available = set_speed != -1;

  if (is_cruise_set && !is_metric) {
    set_speed *= KM_TO_MILE;
  }

  // Handle older routes where vEgoCluster is not set
  v_ego_cluster_seen = v_ego_cluster_seen || car_state.getVEgoCluster() != 0.0;
  float v_ego = v_ego_cluster_seen ? car_state.getVEgoCluster() : car_state.getVEgo();
  speed = std::max<float>(0.0f, v_ego * (is_metric ? MS_TO_KPH : MS_TO_MPH));
}

void HudRenderer::draw(QPainter &p, const QRect &surface_rect) {
  p.save();

  // Draw header gradient
  QLinearGradient bg(0, UI_HEADER_HEIGHT - (UI_HEADER_HEIGHT / 2.5), 0, UI_HEADER_HEIGHT);
  bg.setColorAt(0, QColor::fromRgbF(0, 0, 0, 0.45));
  bg.setColorAt(1, QColor::fromRgbF(0, 0, 0, 0));
  p.fillRect(0, 0, surface_rect.width(), UI_HEADER_HEIGHT, bg);


  if (is_cruise_available) {
    drawSetSpeed(p, surface_rect);
  }
  drawCurrentSpeed(p, surface_rect);
  drawModelTiming(p, surface_rect);

  p.restore();
}

void HudRenderer::drawSetSpeed(QPainter &p, const QRect &surface_rect) {
  // Draw outer box + border to contain set speed
  const QSize default_size = {64, 76};
  QSize set_speed_size = is_metric ? QSize(74, 76) : default_size;
  QRect set_speed_rect(QPoint(22 + (default_size.width() - set_speed_size.width()) / 2, 17), set_speed_size);

  // Draw set speed box
  p.setPen(QPen(QColor(255, 255, 255, 75), 6));
  p.setBrush(QColor(0, 0, 0, 166));
  p.drawRoundedRect(set_speed_rect, 12, 12);

  // Colors based on status
  QColor max_color = QColor(0xa6, 0xa6, 0xa6, 0xff);
  QColor set_speed_color = QColor(0x72, 0x72, 0x72, 0xff);
  if (is_cruise_set) {
    set_speed_color = QColor(255, 255, 255);
    if (status == STATUS_DISENGAGED) {
      max_color = QColor(255, 255, 255);
    } else if (status == STATUS_OVERRIDE) {
      max_color = QColor(0x91, 0x9b, 0x95, 0xff);
    } else {
      max_color = QColor(0x80, 0xd8, 0xa6, 0xff);
    }
  }

  // Draw "MAX" text
  p.setFont(InterFont(15, QFont::DemiBold));
  p.setPen(max_color);
  p.drawText(set_speed_rect.adjusted(0, 10, 0, 0), Qt::AlignTop | Qt::AlignHCenter, tr("MAX"));

  // Draw set speed
  QString setSpeedStr = is_cruise_set ? QString::number(std::nearbyint(set_speed)) : "–";
  p.setFont(InterFont(33, QFont::Bold));
  p.setPen(set_speed_color);
  p.drawText(set_speed_rect.adjusted(0, 28, 0, 0), Qt::AlignTop | Qt::AlignHCenter, setSpeedStr);
}

void HudRenderer::drawCurrentSpeed(QPainter &p, const QRect &surface_rect) {
  QString speedStr = QString::number(std::nearbyint(speed));

  p.setFont(InterFont(65, QFont::Bold));
  drawText(p, surface_rect.center().x(), 78, speedStr);

  p.setFont(InterFont(24));
  drawText(p, surface_rect.center().x(), 107, is_metric ? tr("km/h") : tr("mph"), 74);
}

void HudRenderer::drawModelTiming(QPainter &p, const QRect &surface_rect) {
  if (!model_timing_seen) {
    return;
  }

  const QStringList lines = {
    QString("PP %1 ms").arg(rknn_preprocess_ms, 0, 'f', 1),
    QString("V %1 ms").arg(rknn_vision_ms, 0, 'f', 1),
    QString("P %1 ms").arg(rknn_policy_ms, 0, 'f', 1),
    QString("R %1 ms").arg(rknn_preprocess_ms + rknn_vision_ms + rknn_policy_ms, 0, 'f', 1),
    QString("T %1 ms").arg(model_execution_ms, 0, 'f', 1),
  };

  p.setFont(InterFont(16, QFont::DemiBold));
  QFontMetrics fm(p.font());
  const int pad_x = 10;
  const int pad_y = 7;
  const int line_h = fm.height() + 1;
  int text_w = 0;
  for (const QString &line : lines) {
    text_w = std::max(text_w, fm.horizontalAdvance(line));
  }

  const int box_w = text_w + pad_x * 2;
  const int box_h = line_h * lines.size() + pad_y * 2;
  const int right_margin = 24;
  const int top_limit = UI_HEADER_HEIGHT + 12;
  QRect box(surface_rect.width() - box_w - right_margin,
            std::max(top_limit, surface_rect.center().y() - box_h / 2),
            box_w, box_h);
  p.setPen(Qt::NoPen);
  p.setBrush(QColor(0, 0, 0, 150));
  p.drawRoundedRect(box, 8, 8);

  p.setPen(QColor(255, 255, 255, 230));
  for (int i = 0; i < lines.size(); ++i) {
    const QRect text_rect = box.adjusted(pad_x, pad_y + i * line_h, -pad_x, 0);
    p.drawText(text_rect, Qt::AlignLeft | Qt::AlignTop, lines[i]);
  }
}

void HudRenderer::drawText(QPainter &p, int x, int y, const QString &text, int alpha) {
  QRect real_rect = p.fontMetrics().boundingRect(text);
  real_rect.moveCenter({x, y - real_rect.height() / 2});

  p.setPen(QColor(0xff, 0xff, 0xff, alpha));
  p.drawText(real_rect.x(), real_rect.bottom(), text);
}
