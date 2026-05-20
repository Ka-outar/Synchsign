"""
Métriques d'évaluation pour mesurer la performance du système
"""

import math

class MetricsCalculator:
    """
    Calcule les métriques de précision pour la reconnaissance
    et la traduction des signes
    """
    
    @staticmethod
    def precision(recognized, actual):
        """
        Précision = Vrais Positifs / (Vrais Positifs + Faux Positifs)
        """
        if not recognized:
            return 0.0
        
        true_positives = sum(1 for r in recognized if r in actual)
        false_positives = len(recognized) - true_positives
        
        if true_positives + false_positives == 0:
            return 0.0
        
        return true_positives / (true_positives + false_positives)
    
    @staticmethod
    def recall(recognized, actual):
        """
        Rappel = Vrais Positifs / (Vrais Positifs + Faux Négatifs)
        """
        if not actual:
            return 1.0  # Si rien n'est attendu, tout est correct
        
        true_positives = sum(1 for r in recognized if r in actual)
        false_negatives = len(actual) - true_positives
        
        if true_positives + false_negatives == 0:
            return 0.0
        
        return true_positives / (true_positives + false_negatives)
    
    @staticmethod
    def f1_score(precision_val, recall_val):
        """F1-Score = moyenne harmonique de précision et rappel"""
        if precision_val + recall_val == 0:
            return 0.0
        return 2 * (precision_val * recall_val) / (precision_val + recall_val)
    
    @staticmethod
    def accuracy(correct_predictions, total_predictions):
        """Exactitude globale"""
        if total_predictions == 0:
            return 0.0
        return correct_predictions / total_predictions
    
    @staticmethod
    def confidence_calibration(confidences, correct_predictions, bins=10):
        """
        Calibration de la confiance
        Un système bien calibré a une confiance proche de la précision
        """
        bin_width = 1.0 / bins
        calibration_results = []
        
        for i in range(bins):
            bin_low = i * bin_width
            bin_high = (i + 1) * bin_width
            
            bin_confidences = []
            bin_correct = []
            
            for conf, correct in zip(confidences, correct_predictions):
                if bin_low <= conf < bin_high:
                    bin_confidences.append(conf)
                    bin_correct.append(1 if correct else 0)
            
            if bin_confidences:
                avg_confidence = sum(bin_confidences) / len(bin_confidences)
                accuracy_bin = sum(bin_correct) / len(bin_correct)
                
                calibration_results.append({
                    "bin": i,
                    "range": f"{bin_low:.1f}-{bin_high:.1f}",
                    "avg_confidence": avg_confidence,
                    "accuracy": accuracy_bin,
                    "count": len(bin_confidences)
                })
        
        # Calculer l'erreur de calibration (ECE)
        ece = 0.0
        for r in calibration_results:
            ece += abs(r["avg_confidence"] - r["accuracy"]) * (r["count"] / len(confidences))
        
        return {
            "calibration_bins": calibration_results,
            "expected_calibration_error": ece,
            "is_well_calibrated": ece < 0.1
        }
    
    @staticmethod
    def latency_analysis(timings):
        """Analyser les latences des opérations (ms)"""
        if not timings:
            return {"average": 0, "min": 0, "max": 0}
        
        return {
            "average": sum(timings) / len(timings),
            "min": min(timings),
            "max": max(timings),
            "p95": sorted(timings)[int(len(timings) * 0.95)] if len(timings) > 0 else 0
        }
    
    def evaluate_translation(self, translations, ground_truth):
        """
        Évaluer la qualité de traduction texte → signes
        """
        metrics = []
        
        for trans, truth in zip(translations, ground_truth):
            p = self.precision([trans], [truth])
            r = self.recall([trans], [truth])
            
            metrics.append({
                "predicted": trans,
                "actual": truth,
                "precision": p,
                "recall": r,
                "f1": self.f1_score(p, r),
                "correct": trans == truth
            })
        
        correct_count = sum(1 for m in metrics if m["correct"])
        
        return {
            "individual_metrics": metrics,
            "global_accuracy": self.accuracy(correct_count, len(metrics)),
            "avg_precision": sum(m["precision"] for m in metrics) / len(metrics),
            "avg_recall": sum(m["recall"] for m in metrics) / len(metrics),
            "avg_f1": sum(m["f1"] for m in metrics) / len(metrics)
        }