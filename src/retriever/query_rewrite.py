from __future__ import annotations

import re


class RuleBasedQueryRewriter:
    def rewrite(self, question: str) -> str:
        hints = self._hints(question)
        if not hints:
            return question
        return f"{question}\nEnglish retrieval hints: {'; '.join(hints)}"

    def _hints(self, question: str) -> list[str]:
        lower = question.lower()
        hints: list[str] = []
        mapping = [
            ("标题", "paper title"),
            ("主要", "main problem abstract contribution"),
            ("研究", "study investigates analysis"),
            ("问题", "problem challenge limitation"),
            ("方法", "method approach framework"),
            ("组件", "components CAPO ATM"),
            ("组成", "components consists of CAPO ATM"),
            ("几何", "token geometry geometrical properties MSE angle norm"),
            ("属性", "properties norm angle angular distance"),
            ("语义绑定", "semantic binding text-image alignment"),
            ("评测", "evaluation benchmark metrics"),
            ("指标", "metrics BLIP-VQA GenEval CIC VQAScore VIEScore"),
            ("提升", "improvement increase gain compared to"),
            ("数据集", "dataset prompts subsets"),
            ("构造", "constructed template prompts"),
            ("局限", "limitations failure cases"),
            ("限制", "limitations failure cases"),
            ("用户研究", "user study participants semantic alignment"),
            ("参与者", "participants user study"),
            ("语义对齐", "semantic alignment text-image semantic alignment"),
            ("计算成本", "computation costs sampling time peak memory"),
            ("采样时间", "sampling time inference time"),
            ("显存", "peak memory GPU memory"),
            ("损失", "loss entropy Bhattacharyya"),
            ("基线", "baseline baselines ToMe StructureDiffusion Attend-and-Excite SynGen Magnet"),
        ]
        for key, hint in mapping:
            if key in question:
                hints.append(hint)

        for match in re.finditer(r"(?:table|表)\s*([0-9]+)", lower):
            number = match.group(1)
            hints.append(f"Table {number} table caption rows values")
        for match in re.finditer(r"(?:figure|fig\.?|图)\s*([0-9]+)", lower):
            number = match.group(1)
            hints.append(f"Figure {number} Fig. {number} figure caption")

        explicit_terms = [
            "tome",
            "tokebi",
            "capo",
            "atm",
            "geometry",
            "token geometry",
            "geneval",
            "viescore",
            "t2i-compbench",
            "mse",
            "ets",
        ]
        for term in explicit_terms:
            if term in lower:
                hints.append(term)

        if "geometry" in lower:
            hints.append("token geometry geometrical properties MSE angle norm")

        return self._dedupe(hints)

    def _dedupe(self, values: list[str]) -> list[str]:
        seen: set[str] = set()
        unique: list[str] = []
        for value in values:
            key = value.lower()
            if key in seen:
                continue
            seen.add(key)
            unique.append(value)
        return unique[:12]
